
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

# Stage 1: Load datasets
orders = pd.read_csv(DATA_DIR / "raw_orders.csv")
products = pd.read_csv(DATA_DIR / "products.csv")

print("CAMPUS STATIONERY SALES REPORT")
print("-" * 40)

# Stage 2: Inspect and profile data
print("\nOriginal Rows:", len(orders))
print("\nColumn Data Types:\n", orders.dtypes)
print("\nMissing Values:\n", orders.isnull().sum())

exact_duplicates = orders.duplicated().sum()

conflicting_ids = orders[
    orders["order_id"].notna()
    & orders["order_id"].duplicated(keep=False)
]

conflict_count = conflicting_ids["order_id"].nunique()

print("\nExact Duplicates:", exact_duplicates)
print("Conflicting Order IDs:", conflict_count)

# Save profile
profile = pd.DataFrame({
    "Metric": [
        "Input Rows",
        "Exact Duplicates",
        "Missing Regions",
        "Invalid Quantity Candidates",
        "Repeated Order ID Rows",
        "Conflicting Order IDs"
    ],
    "Value": [
        len(orders),
        exact_duplicates,
        orders["region"].isna().sum(),
        (pd.to_numeric(
            orders["quantity"], errors="coerce"
        ) <= 0).sum(),
        len(conflicting_ids),
        conflict_count
    ]
})

profile.to_csv(OUTPUT_DIR / "profile.csv", index=False)

# Stage 3: Clean and validate data

# Remove only exact duplicates
duplicates = orders[orders.duplicated(keep="first")].copy()
duplicates["rejection_reason"] = "Exact duplicate removed"

data = orders.drop_duplicates().copy()

# Clean text columns
for col in ["order_id", "product_code", "region"]:
    data[col] = data[col].astype("string").str.strip()

# Replace empty regions with missing values
data["region"] = data["region"].replace("", pd.NA)

# Convert numeric columns
data["quantity"] = pd.to_numeric(
    data["quantity"], errors="coerce"
)

data["unit_price"] = pd.to_numeric(
    data["unit_price"], errors="coerce"
)

# Identify conflicting order IDs
conflict_ids = data.loc[
    data["order_id"].notna()
    & data["order_id"].duplicated(keep=False),
    "order_id"
].unique()

# Prepare rejection reasons
reasons = pd.Series("", index=data.index, dtype="object")

def add_reason(mask, message):
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda old: old + ("; " if old else "") + message
    )

add_reason(
    data["order_id"].isna() | data["order_id"].eq(""),
    "Missing order ID"
)

add_reason(
    data["order_id"].isin(conflict_ids),
    "Conflicting order ID"
)

add_reason(
    data["product_code"].isna() | data["product_code"].eq(""),
    "Missing product code"
)

add_reason(
    data["quantity"].isna()
    | (data["quantity"] <= 0)
    | (data["quantity"] % 1 != 0),
    "Invalid quantity"
)

add_reason(
    data["unit_price"].isna()
    | (data["unit_price"] <= 0)
    | (data["unit_price"] % 1 != 0),
    "Invalid unit price"
)

# Missing region is allowed and represented as Unknown
data["region"] = data["region"].fillna("Unknown")

# Reject invalid records
invalid_mask = reasons.ne("")

rejected = data.loc[invalid_mask].copy()
rejected["rejection_reason"] = reasons.loc[invalid_mask]

# Keep valid records
clean = data.loc[~invalid_mask].copy()

# Stage 4: Merge product lookup

if products["product_code"].duplicated().any():
    raise ValueError("Duplicate product codes in products.csv")

clean = clean.merge(
    products,
    on="product_code",
    how="left",
    validate="many_to_one",
    indicator=True
)

# Reject unknown product codes
unknown_products = clean["_merge"] == "left_only"

unknown_rejected = clean.loc[unknown_products].copy()
unknown_rejected["rejection_reason"] = "Unknown product code"

rejected = pd.concat(
    [rejected, unknown_rejected],
    ignore_index=True
)

clean = clean.loc[~unknown_products].copy()
clean.drop(columns=["_merge"], inplace=True)

# Calculate revenue
clean["quantity"] = clean["quantity"].astype(int)
clean["unit_price"] = clean["unit_price"].astype(int)

clean["revenue"] = clean["quantity"] * clean["unit_price"]

# Check unique order IDs
assert clean["order_id"].is_unique
assert (clean["quantity"] > 0).all()
assert (clean["unit_price"] > 0).all()

# Stage 5: Create summary
summary = (
    clean.groupby(["region", "category"], as_index=False)
    .agg(
        total_quantity=("quantity", "sum"),
        total_revenue=("revenue", "sum"),
        total_orders=("order_id", "count")
    )
)

# Check revenue reconciliation
detail_total = clean["revenue"].sum()
summary_total = summary["total_revenue"].sum()

assert detail_total == summary_total

# Save output files
clean.to_csv(OUTPUT_DIR / "clean_orders.csv", index=False)
rejected.to_csv(OUTPUT_DIR / "rejected_orders.csv", index=False)

summary.to_csv(
    OUTPUT_DIR / "region_category_summary.csv",
    index=False
)

# Generate written report
category_sales = (
    clean.groupby("category")["revenue"].sum()
)

top_category = category_sales.idxmax()
top_revenue = category_sales.max()

missing_regions = orders["region"].isna().sum()

report = f"""
CAMPUS STATIONERY SALES REPORT
================================

DATA PROFILE
------------
Input records: {len(orders)}
Exact duplicates removed: {exact_duplicates}
Conflicting order IDs: {conflict_count}
Accepted orders: {len(clean)}
Rejected records: {len(rejected)}

SALES ANALYSIS
--------------
Total observed revenue: Rs. {detail_total}
Highest revenue category: {top_category}
Category revenue: Rs. {top_revenue}

DATA QUALITY FINDINGS
---------------------
1. {missing_regions} record(s) had missing region information.
   These were retained under Unknown region.

2. {len(rejected)} records were rejected or removed.
   Refer to rejected_orders.csv for rejection reasons.

3. Conflicting order IDs were rejected completely
   to avoid incorrect sales calculations.

CONCLUSION
----------
The {top_category} category generated the highest
observed revenue of Rs. {top_revenue}.

Missing region information limits accurate
regional sales comparisons.

This report describes observed sales only.
It does not estimate future demand.

RECONCILIATION
--------------
Detail revenue: Rs. {detail_total}
Summary revenue: Rs. {summary_total}
Revenue reconciled: {detail_total == summary_total}
"""

with open(OUTPUT_DIR / "report.txt", "w", encoding="utf-8") as f:
    f.write(report)

print("\nAccepted Orders:", len(clean))
print("Rejected Records:", len(rejected))
print("Total Revenue: Rs.", detail_total)
print("Highest Revenue Category:", top_category)

print("\nAll output files generated successfully!")
print("Check the outputs folder.")

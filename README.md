
# Campus Stationery Sales Report

## 1. Project Description

The Campus Stationery Sales Report is a data
analysis project developed using Python and Pandas.

The main objective is to analyze stationery shop
sales and identify which product categories and
regions contribute the highest revenue.

The project performs data inspection, cleaning,
validation, merging and sales summarization.

## 2. Technologies Used

- Python 3
- Pandas
- CSV datasets
- Git and GitHub

## 3. Project Structure

Campus-Stationery-Sales-Report/

- data/
  - raw_orders.csv
  - products.csv
- outputs/
  - clean_orders.csv
  - rejected_orders.csv
  - profile.csv
  - region_category_summary.csv
  - report.txt
- prepare.py
- README.md
- requirements.txt
- .gitignore

## 4. Dataset Description

### Raw Orders Dataset

Each row represents one stationery order.

| Column | Description |
|---|---|
| order_id | Unique order identifier |
| product_code | Product identification code |
| region | Sales region |
| quantity | Number of items sold |
| unit_price | Price per item in rupees |

### Product Lookup Dataset

| Column | Description |
|---|---|
| product_code | Product identification code |
| product_name | Name of the product |
| category | Product category |

## 5. Data Cleaning Rules

1. Remove only exact duplicate records.
2. Reject missing order IDs.
3. Reject all records with conflicting order IDs.
4. Reject missing or invalid product codes.
5. Quantity must be a positive whole number.
6. Unit price must be a positive whole number.
7. Missing regions are represented as Unknown.
8. Product codes must exist in the product lookup.
9. Zero and negative prices are not accepted.

## 6. Data Processing

The project follows five stages:

1. Define and load datasets.
2. Inspect and profile the data.
3. Clean and validate records.
4. Merge product information and calculate revenue.
5. Generate regional and category summaries.

Revenue is calculated using:

Revenue = Quantity * Unit Price

The product lookup is merged using a
many-to-one relationship.

## 7. Installation Requirements

Install Python 3.

Install the required library:

pip install -r requirements.txt

## 8. How to Run the Project

1. Download or clone this repository.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Install dependencies:

   pip install -r requirements.txt

5. Run the Python program:

   python prepare.py

6. Check the generated files in the outputs folder.

## 9. Output Files

- clean_orders.csv:
  Contains accepted and validated orders.

- rejected_orders.csv:
  Contains duplicate or invalid records
  with rejection reasons.

- profile.csv:
  Contains input data quality information.

- region_category_summary.csv:
  Contains regional and category sales totals.

- report.txt:
  Contains project findings and conclusions.

## 10. Testing and Edge Cases

The following test cases are included:

1. Missing region:
   Retained as Unknown.

2. Negative quantity:
   Rejected as invalid quantity.

3. Conflicting order ID:
   All records sharing the conflicting ID
   are rejected.

4. Exact duplicate:
   Only one copy is retained.

5. Unknown product code:
   Rejected during product lookup validation.

## 11. Findings and Limitations

The highest revenue category is identified
from the accepted sales records.

Missing region information limits accurate
regional comparisons.

The dataset contains synthetic orders and
does not represent actual customer purchases.

The report describes observed sales and
does not predict future demand.

## 12. Conclusion

This project demonstrates how Python and Pandas
can be used to clean, validate and analyze
sales data.

It produces reliable output files and
reconciled sales summaries for reporting.

### CSV vs JSON — Data Types

CSV stores all values as text, so numeric values must be converted using `int()` or `float()` before calculations.

JSON preserves data types such as integers, floats, strings, lists, and dictionaries, so `json.load()` automatically converts numeric values into Python numbers.



# Week 04 — Python File Handling, CSV & JSON

**Course:** Ostad Data Engineering Bootcamp — Batch 01  
**Module:** 04  
**Topics:** File Handling, Data Processing, CSV, JSON, Dictionaries and Data Aggregation

## 🎯 Learning Objectives

This week focused on processing raw sales data using Python and converting it into structured formats.

Key learning objectives:

- Read and process raw text files using Python.
- Parse raw records into Python dictionaries.
- Filter cancelled orders.
- Perform product-wise and date-wise sales aggregation.
- Write and read CSV files using Python's `csv` module.
- Generate structured JSON reports.
- Understand data type handling in CSV and JSON.

## 📝 Assignment Overview

The assignment used a sample sales dataset from **ThelaGari**.

Source dataset:

```text
module-04/data/raw_sales_week2.txt
```

### Level 1 — Sales Data Processing

Implemented Python functions to:

- Parse semicolon-separated sales records.
- Clean order IDs and customer names.
- Convert quantities and amounts into numeric values.
- Exclude cancelled orders from sales calculations.
- Calculate product-wise sales and order counts.
- Identify the top-selling product.
- Calculate the grand total.

### Level 2 — CSV Processing

Created two CSV files using Python's `csv` module.

**1. sales_week2_clean.csv**

- Contains 16 valid sales records.
- Includes all required columns and headers.
- Generated using `csv.DictWriter`.
- Read back using `csv.DictReader`.
- Converted numeric strings into Python numeric values using `int()` and `float()`.

**2. item_summary.csv**

- Contains 9 unique products.
- Includes product name, order count, and total sales.
- Sorted alphabetically by product name.

### Level 3 — JSON Reporting

Created a structured JSON report using Python's `json` module.

**Generated file:** `output/report_week2.json`

The report contains:

- Company name and reporting week.
- Counted and cancelled order totals.
- Grand total sales.
- Top-selling product details.
- Product-wise sales summary.
- Date-wise sales summary.

Used:

- `json.dump()` to write the report.
- `json.load()` to read the report.
- `ensure_ascii=False` to preserve Unicode characters.
- `indent=2` for readable JSON formatting.

## 📊 Assignment Results

| Metric | Result |
|---|---:|
| Total records | 18 |
| Cancelled orders | 2 |
| Counted orders | 16 |
| Unique products | 9 |
| Grand total sales | ৳8,785.00 |
| Top-selling product | Miniket Chal 5kg |
| Top product sales | ৳4,341.75 |
| Orders for top product | 4 |

### CSV Validation

```text
CSV Records Read: 16
CSV Total: ৳8785.00
Original Total: ৳8785.00
```

### JSON Validation

```python
type(loaded_report["grand_total"])
# <class 'float'>

loaded_report["top_item"]["item_name"]
# Miniket Chal 5kg
```

## 📁 Project Structure

```text
week-04/
├── README.md
├── item_report.py
├── sales_tools.py
├── to_csv.py
├── to_json.py
└── output/
    ├── sales_week2_clean.csv
    ├── item_summary.csv
    └── report_week2.json
```

## 🧠 Key Learnings

### 1. CSV vs JSON Data Types

CSV stores values as text, so numeric values must be converted using `int()` or `float()` before performing calculations.

JSON preserves data types such as integers, floats, strings, lists, and dictionaries. Therefore, `json.load()` automatically converts numeric values into Python numbers.

### 2. Python Dictionaries for Aggregation

Learned how to use dictionaries to group sales records by product and date, calculate totals, and count orders efficiently.

### 3. File Handling

Practiced reading raw text files, writing structured CSV and JSON files, and validating generated output by reading the files again.

## 🛠️ Technologies Used

- Python
- Python `csv` module
- Python `json` module
- Dictionaries and Functions
- Linux Terminal
- Git and GitHub

---

**Week 04 Status:** Completed ✅

*Learning by building, testing, and understanding real-world data processing workflows.*
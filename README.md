# Retail Sales Data Analysis Using Apache Spark

This project analyzes retail sales data using Apache Spark (PySpark) with both a command-line interface and a web interface.

## Features
1. Data loading with SparkSession
2. Data cleaning (removing nulls, trimming, calculating totals)
3. Basic analytics calculations
4. Data visualization with matplotlib
5. Spark SQL queries
6. Formatted output
7. Web interface with Flask for user input of results

## Requirements
- Python 3.x
- Apache Spark (via PySpark)
- Matplotlib
- Flask
- Pandas

## Installation
```bash
pip install -r requirements.txt
```

## Running the Analysis

### Command Line Interface
```bash
python sales_analysis.py
```

### Web Interface
```bash
python app.py
```
Then open your browser to http://localhost:5000

## Output
The program will display formatted analysis results and save two charts:
1. `revenue_by_category.png` - Bar chart showing revenue by product category
2. `top_5_products.png` - Bar chart showing top 5 highest selling products by revenue

## Dataset
The project uses `sales.csv` which contains:
- date: Transaction date
- product: Product name
- price: Product price
- quantity: Number of items sold
- category: Product category
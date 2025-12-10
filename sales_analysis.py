from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, sum as spark_sum, desc, avg
import matplotlib.pyplot as plt

# 1. Load the dataset using SparkSession
def load_dataset(spark):
    """
    Load the sales dataset with proper configuration
    """
    df = spark.read.option("header", "true").option("inferSchema", "true").csv("sales.csv")
    return df

# 2. Data Cleaning
def clean_data(df):
    """
    Clean the data by removing null/empty rows, trimming names, and creating total column
    """
    # Remove null or empty rows
    df_clean = df.dropna()
    
    # Trim product and category names
    df_clean = df_clean.withColumn("product", trim(col("product")))
    df_clean = df_clean.withColumn("category", trim(col("category")))
    
    # Create a new column total = price * quantity
    df_clean = df_clean.withColumn("total", col("price") * col("quantity"))
    
    return df_clean

# 3. Basic Analytics Implementation
def calculate_analytics(df):
    """
    Calculate various analytics metrics
    """
    # Total revenue: sum of all total
    total_revenue = df.agg(spark_sum("total")).collect()[0][0]
    
    # Revenue by product: groupBy(product)
    revenue_by_product = df.groupBy("product").agg(spark_sum("total").alias("revenue")).orderBy(desc("revenue"))
    
    # Revenue by category: groupBy(category)
    revenue_by_category = df.groupBy("category").agg(spark_sum("total").alias("revenue")).orderBy(desc("revenue"))
    
    # Most sold product (by quantity)
    most_sold_product = df.groupBy("product").agg(spark_sum("quantity").alias("total_quantity")).orderBy(desc("total_quantity")).first()["product"]
    
    # Average order value
    avg_order_value = df.agg(avg("total")).collect()[0][0]
    
    # Top 5 highest selling products (by revenue)
    top_5_products = df.groupBy("product").agg(spark_sum("total").alias("revenue")).orderBy(desc("revenue")).limit(5)
    
    return total_revenue, revenue_by_product, revenue_by_category, most_sold_product, avg_order_value, top_5_products

# 4. Visualization (Optional)
def create_visualizations(revenue_by_category, top_5_products):
    """
    Create bar charts for visualization
    """
    # Collect data for plotting
    categories = [row['category'] for row in revenue_by_category.collect()]
    category_revenues = [row['revenue'] for row in revenue_by_category.collect()]
    
    products = [row['product'] for row in top_5_products.collect()]
    product_revenues = [row['revenue'] for row in top_5_products.collect()]
    
    # Bar chart for revenue by category
    plt.figure(figsize=(10, 6))
    plt.bar(categories, category_revenues, color='skyblue')
    plt.xlabel('Category')
    plt.ylabel('Revenue')
    plt.title('Revenue by Category')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('revenue_by_category.png')
    print("Revenue by category chart saved as 'revenue_by_category.png'")
    
    # Bar chart for top 5 products
    plt.figure(figsize=(10, 6))
    plt.bar(products, product_revenues, color='lightgreen')
    plt.xlabel('Product')
    plt.ylabel('Revenue')
    plt.title('Top 5 Highest Selling Products by Revenue')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('top_5_products.png')
    print("Top 5 products chart saved as 'top_5_products.png'")

# 5. Spark SQL Implementation
def run_spark_sql_queries(spark, df):
    """
    Create a temp table and run SQL queries
    """
    # Create a temporary view
    df.createOrReplaceTempView("sales_table")
    
    # Total revenue
    total_revenue_sql = spark.sql("SELECT SUM(total) as total_revenue FROM sales_table").collect()[0]['total_revenue']
    
    # List all products with their revenue
    products_revenue_sql = spark.sql("""
        SELECT product, SUM(total) as revenue 
        FROM sales_table 
        GROUP BY product 
        ORDER BY revenue DESC
    """)
    
    # Top 5 categories by revenue
    top_categories_sql = spark.sql("""
        SELECT category, SUM(total) as revenue 
        FROM sales_table 
        GROUP BY category 
        ORDER BY revenue DESC 
        LIMIT 5
    """)
    
    return total_revenue_sql, products_revenue_sql, top_categories_sql

# 6. Final Output Formatting
def print_results(total_revenue, revenue_by_category, revenue_by_product, 
                  most_sold_product, avg_order_value, top_5_products):
    """
    Print formatted results
    """
    print("=" * 50)
    print("RETAIL SALES DATA ANALYSIS RESULTS")
    print("=" * 50)
    
    # Total revenue
    print(f"\nTotal Revenue: ${total_revenue:.2f}")
    
    # Top product
    print(f"\nMost Sold Product: {most_sold_product}")
    
    # Revenue by category
    print("\nRevenue by Category:")
    print("-" * 30)
    for row in revenue_by_category.collect():
        print(f"{row['category']}: ${row['revenue']:.2f}")
    
    # Revenue by product
    print("\nRevenue by Product:")
    print("-" * 30)
    for row in revenue_by_product.collect():
        print(f"{row['product']}: ${row['revenue']:.2f}")
    
    # Average order value
    print(f"\nAverage Order Value: ${avg_order_value:.2f}")

# Main execution
if __name__ == "__main__":
    # Create SparkSession
    spark = SparkSession.builder \
        .appName("Retail Sales Data Analysis") \
        .master("local[*]") \
        .getOrCreate()
    
    try:
        # Load dataset
        print("Loading dataset...")
        df = load_dataset(spark)
        
        # Data cleaning
        print("Cleaning data...")
        df_clean = clean_data(df)
        
        # Basic analytics
        print("Calculating analytics...")
        total_revenue, revenue_by_product, revenue_by_category, most_sold_product, avg_order_value, top_5_products = calculate_analytics(df_clean)
        
        # Spark SQL queries
        print("Running Spark SQL queries...")
        total_revenue_sql, products_revenue_sql, top_categories_sql = run_spark_sql_queries(spark, df_clean)
        
        # Print final output
        print_results(total_revenue, revenue_by_category, revenue_by_product, 
                      most_sold_product, avg_order_value, top_5_products)
        
        # Create visualizations
        print("\nCreating visualizations...")
        create_visualizations(revenue_by_category, top_5_products)
        
        print("\nAnalysis complete!")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
    
    finally:
        # Stop SparkSession
        spark.stop()
from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
import os
from werkzeug.utils import secure_filename
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = 'retail_sales_analysis_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Create static folder for charts if it doesn't exist
os.makedirs('static', exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'csv'}

def analyze_sales_data_pandas(file_path):
    """
    Analyze sales data using Pandas as fallback
    """
    try:
        # Load dataset
        df = pd.read_csv(file_path)
        
        # Data cleaning
        df_clean = df.dropna()
        df_clean['product'] = df_clean['product'].str.strip()
        df_clean['category'] = df_clean['category'].str.strip()
        df_clean['total'] = df_clean['price'] * df_clean['quantity']
        
        # Basic analytics
        total_revenue = df_clean['total'].sum()
        
        revenue_by_product = df_clean.groupby('product')['total'].sum().sort_values(ascending=False).head(10).reset_index()
        revenue_by_product.columns = ['product', 'revenue']  # Rename columns for consistency
        
        revenue_by_category = df_clean.groupby('category')['total'].sum().sort_values(ascending=False).reset_index()
        revenue_by_category.columns = ['category', 'revenue']  # Rename columns for consistency
        
        most_sold_product = df_clean.groupby('product')['quantity'].sum().sort_values(ascending=False).head(1).index[0]
        
        avg_order_value = df_clean['total'].mean()
        
        top_5_products = df_clean.groupby('product')['total'].sum().sort_values(ascending=False).head(5).reset_index()
        top_5_products.columns = ['product', 'revenue']  # Rename columns for consistency
        
        # Create visualizations
        create_visualizations(revenue_by_category, top_5_products)
        
        # Return results
        return {
            'total_revenue': total_revenue,
            'most_sold_product': most_sold_product,
            'avg_order_value': avg_order_value,
            'revenue_by_product': revenue_by_product,
            'revenue_by_category': revenue_by_category,
            'top_5_products': top_5_products
        }
    except Exception as e:
        raise Exception(f"Error analyzing data: {str(e)}")

def create_visualizations(revenue_by_category, top_5_products):
    """
    Create bar charts for visualization with Indian Rupee notation
    """
    # Bar chart for revenue by category
    plt.figure(figsize=(10, 6))
    plt.bar(revenue_by_category['category'], revenue_by_category['revenue'], color='skyblue')
    plt.xlabel('Category')
    plt.ylabel('Revenue (₹)')
    plt.title('Revenue by Category')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join('static', 'revenue_by_category.png'))
    plt.close()
    
    # Bar chart for top 5 products
    plt.figure(figsize=(10, 6))
    plt.bar(top_5_products['product'], top_5_products['revenue'], color='lightgreen')
    plt.xlabel('Product')
    plt.ylabel('Revenue (₹)')
    plt.title('Top 5 Highest Selling Products by Revenue')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join('static', 'top_5_products.png'))
    plt.close()

@app.route('/')
def index():
    # Automatically analyze sample data and show results
    try:
        results = analyze_sales_data_pandas('sales.csv')
        return render_template('results.html', results=results)
    except Exception as e:
        flash(f'Error analyzing sample data: {str(e)}')
        return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected')
            return redirect(request.url)
        
        file = request.files['file']
        
        # Check if file was selected
        if file.filename == '':
            flash('No file selected')
            return redirect(request.url)
        
        # Check if file type is allowed
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            try:
                # Analyze the uploaded data
                results = analyze_sales_data_pandas(file_path)
                
                # Pass results to results template
                return render_template('results.html', results=results)
            except Exception as e:
                flash(f'Error analyzing data: {str(e)}')
                return redirect(url_for('upload_file'))
        else:
            flash('Invalid file type. Please upload a CSV file.')
            return redirect(request.url)
    
    return render_template('upload.html')

@app.route('/sample-analysis')
def sample_analysis():
    try:
        # Analyze the sample data
        results = analyze_sales_data_pandas('sales.csv')
        return render_template('results.html', results=results)
    except Exception as e:
        flash(f'Error analyzing sample data: {str(e)}')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
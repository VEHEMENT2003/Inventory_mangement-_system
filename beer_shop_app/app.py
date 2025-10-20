"""
Beer Shop Billing and Inventory Management System
Flask Backend Application
"""

from flask import Flask, render_template, jsonify, request, send_file
import sqlite3
from datetime import datetime, timedelta
import os
import logging
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from io import BytesIO

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True

# Environment-based configuration
DEBUG_MODE = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
HOST = os.environ.get('FLASK_HOST', '127.0.0.1')
PORT = int(os.environ.get('FLASK_PORT', 5000))

# Configure logging
if DEBUG_MODE:
    logging.basicConfig(level=logging.DEBUG)
else:
    logging.basicConfig(level=logging.INFO)

# Database configuration
DATABASE = 'database.db'

def get_db():
    """Create a database connection with error handling"""
    try:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database connection error: {e}")
        raise

def init_db():
    """Initialize database with tables and seed data"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Create tables table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tables (
            table_id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT NOT NULL,
            status TEXT DEFAULT 'Free'
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER,
            order_type TEXT DEFAULT 'Dine-In',
            status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES tables(table_id)
        )
    ''')
    
    # Create order_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            product_name TEXT,
            product_type TEXT,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    ''')
    
    # Create beer_inventory table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS beer_inventory (
            beer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            beer_name TEXT NOT NULL,
            stock_qty INTEGER DEFAULT 0,
            unit_price REAL,
            reorder_level INTEGER DEFAULT 10
        )
    ''')
    
    # Create other_inventory table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS other_inventory (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            stock_qty INTEGER DEFAULT 0,
            unit_price REAL,
            reorder_level INTEGER DEFAULT 5
        )
    ''')
    
    # Create sales table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            total_amount REAL,
            tax_amount REAL,
            final_amount REAL,
            payment_method TEXT,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    ''')
    
    # Create expenses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_name TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            description TEXT
        )
    ''')
    
    # Check if tables are empty and insert seed data
    cursor.execute('SELECT COUNT(*) as count FROM tables')
    if cursor.fetchone()['count'] == 0:
        # Insert 6 tables + 1 parcel
        tables_data = [
            ('Table 1', 'Free'),
            ('Table 2', 'Free'),
            ('Table 3', 'Free'),
            ('Table 4', 'Free'),
            ('Table 5', 'Free'),
            ('Table 6', 'Free'),
            ('Parcel', 'Free')
        ]
        cursor.executemany('INSERT INTO tables (table_name, status) VALUES (?, ?)', tables_data)
    
    # Ensure an additional Parcel 2 exists (idempotent)
    cursor.execute('SELECT COUNT(*) as count FROM tables WHERE table_name = ?', ('Parcel 2',))
    if cursor.fetchone()['count'] == 0:
        cursor.execute('INSERT INTO tables (table_name, status) VALUES (?, ?)', ('Parcel 2', 'Free'))
    
    # Insert seed beer data if empty
    cursor.execute('SELECT COUNT(*) as count FROM beer_inventory')
    if cursor.fetchone()['count'] == 0:
        beer_data = [
            ('Kingfisher Premium', 100, 150.00, 20),
            ('Budweiser', 80, 180.00, 15),
            ('Corona Extra', 60, 200.00, 15),
            ('Heineken', 70, 190.00, 15),
            ('Tuborg', 90, 140.00, 20),
            ('Carlsberg', 75, 160.00, 15),
            ('Bira White', 50, 170.00, 10),
            ('Hoegaarden', 40, 220.00, 10)
        ]
        cursor.executemany('''
            INSERT INTO beer_inventory (beer_name, stock_qty, unit_price, reorder_level) 
            VALUES (?, ?, ?, ?)
        ''', beer_data)
    
    # Insert seed other products data if empty
    cursor.execute('SELECT COUNT(*) as count FROM other_inventory')
    if cursor.fetchone()['count'] == 0:
        other_data = [
            ('Peanuts', 200, 50.00, 30),
            ('Chips', 150, 40.00, 25),
            ('Soda', 180, 30.00, 40),
            ('Water Bottle', 250, 20.00, 50),
            ('Chicken Wings', 80, 180.00, 20),
            ('French Fries', 100, 100.00, 15),
            ('Paneer Tikka', 60, 150.00, 10),
            ('Nachos', 70, 120.00, 15)
        ]
        cursor.executemany('''
            INSERT INTO other_inventory (product_name, stock_qty, unit_price, reorder_level) 
            VALUES (?, ?, ?, ?)
        ''', other_data)
    
    conn.commit()
    conn.close()

# Initialize database on startup
if not os.path.exists(DATABASE):
    init_db()
else:
    # Ensure tables exist even if db file exists
    init_db()

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(sqlite3.Error)
def database_error(error):
    logging.error(f"Database error: {error}")
    return jsonify({'error': 'Database error occurred'}), 500

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Dashboard - Show all tables and their status"""
    return render_template('index.html')

@app.route('/order/<int:table_id>')
def order(table_id):
    """Order management page for a specific table"""
    return render_template('order.html', table_id=table_id)

@app.route('/inventory')
def inventory():
    """Inventory management page"""
    return render_template('inventory.html')

@app.route('/reports')
def reports():
    """Reports page"""
    return render_template('reports.html')

@app.route('/expenses')
def expenses():
    """Expenses management page"""
    return render_template('expenses.html')

# ==================== API ROUTES ====================

@app.route('/api/tables', methods=['GET'])
def get_tables():
    """Get all tables with their status"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tables')
    tables = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(tables)

@app.route('/api/inventory/beers', methods=['GET'])
def get_beers():
    """Get all beer inventory"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM beer_inventory ORDER BY beer_name')
    beers = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(beers)

@app.route('/api/inventory/others', methods=['GET'])
def get_others():
    """Get all other products inventory"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM other_inventory ORDER BY product_name')
    others = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(others)

@app.route('/api/inventory/beer/<int:beer_id>', methods=['PUT'])
def update_beer(beer_id):
    """Update beer inventory"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE beer_inventory 
        SET beer_name=?, stock_qty=?, unit_price=?, reorder_level=?
        WHERE beer_id=?
    ''', (data['beer_name'], data['stock_qty'], data['unit_price'], 
          data['reorder_level'], beer_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/inventory/other/<int:product_id>', methods=['PUT'])
def update_other(product_id):
    """Update other product inventory"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE other_inventory 
        SET product_name=?, stock_qty=?, unit_price=?, reorder_level=?
        WHERE product_id=?
    ''', (data['product_name'], data['stock_qty'], data['unit_price'], 
          data['reorder_level'], product_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/inventory/beer/<int:beer_id>', methods=['DELETE'])
def delete_beer(beer_id):
    """Delete beer from inventory"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM beer_inventory WHERE beer_id=?', (beer_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/inventory/other/<int:product_id>', methods=['DELETE'])
def delete_other(product_id):
    """Delete other product from inventory"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM other_inventory WHERE product_id=?', (product_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/inventory/beer', methods=['POST'])
def add_beer():
    """Add new beer to inventory"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO beer_inventory (beer_name, stock_qty, unit_price, reorder_level)
        VALUES (?, ?, ?, ?)
    ''', (data['beer_name'], data['stock_qty'], data['unit_price'], data['reorder_level']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/inventory/other', methods=['POST'])
def add_other():
    """Add new other product to inventory"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO other_inventory (product_name, stock_qty, unit_price, reorder_level)
        VALUES (?, ?, ?, ?)
    ''', (data['product_name'], data['stock_qty'], data['unit_price'], data['reorder_level']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses ORDER BY expense_date DESC')
    expenses = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(expenses)

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add new expense"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO expenses (expense_name, amount, description)
        VALUES (?, ?, ?)
    ''', (data['expense_name'], data['amount'], data.get('description', '')))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete expense"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM expenses WHERE expense_id=?', (expense_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    """Update expense"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE expenses 
        SET expense_name=?, amount=?, description=?
        WHERE expense_id=?
    ''', (data['expense_name'], data['amount'], data.get('description', ''), expense_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/order', methods=['POST'])
def create_order():
    """Create a new order for a table"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        table_id = data.get('table_id')
        if not table_id:
            return jsonify({'error': 'table_id is required'}), 400
            
        order_type = data.get('order_type', 'Dine-In')
    except Exception as e:
        return jsonify({'error': f'Invalid JSON data: {str(e)}'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Create new order
    cursor.execute('''
        INSERT INTO orders (table_id, order_type, status)
        VALUES (?, ?, 'Open')
    ''', (table_id, order_type))
    order_id = cursor.lastrowid
    
    # Add SNX item automatically to every new order
    cursor.execute('''
        INSERT INTO order_items (order_id, product_id, product_name, product_type, quantity, price)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (order_id, 0, 'SNX (Snacks)', 'snacks', 0, 10.00))
    
    # Update table status
    cursor.execute('UPDATE tables SET status=? WHERE table_id=?', ('Occupied', table_id))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'order_id': order_id})

@app.route('/api/order/<int:table_id>/current', methods=['GET'])
def get_current_order(table_id):
    """Get current open order for a table"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM orders 
        WHERE table_id=? AND status='Open' 
        ORDER BY created_at DESC LIMIT 1
    ''', (table_id,))
    order = cursor.fetchone()
    
    if order:
        order_dict = dict(order)
        order_id = order_dict['order_id']
        
        # Get order items
        cursor.execute('SELECT * FROM order_items WHERE order_id=?', (order_id,))
        items = [dict(row) for row in cursor.fetchall()]
        order_dict['items'] = items
        
        conn.close()
        return jsonify(order_dict)
    
    conn.close()
    return jsonify(None)

@app.route('/api/order/<int:order_id>/add_item', methods=['POST'])
def add_order_item(order_id):
    """Add item to an order"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        product_id = data.get('product_id')
        product_type = data.get('product_type')  # 'beer' or 'other'
        quantity = data.get('quantity', 1)
        
        if not product_id or not product_type:
            return jsonify({'error': 'Missing required fields'}), 400
            
    except Exception as e:
        return jsonify({'error': f'Invalid JSON data: {str(e)}'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get product details
    if product_type == 'beer':
        cursor.execute('SELECT beer_name, unit_price, stock_qty FROM beer_inventory WHERE beer_id=?', (product_id,))
        product = cursor.fetchone()
        if not product:
            conn.close()
            return jsonify({'error': 'Product not found'}), 404
        product_name = product['beer_name']
        stock_qty = product['stock_qty']
    else:
        cursor.execute('SELECT product_name, unit_price, stock_qty FROM other_inventory WHERE product_id=?', (product_id,))
        product = cursor.fetchone()
        if not product:
            conn.close()
            return jsonify({'error': 'Product not found'}), 404
        product_name = product['product_name']
        stock_qty = product['stock_qty']
    
    unit_price = product['unit_price']
    
    # Check stock availability
    if stock_qty < quantity:
        conn.close()
        return jsonify({'error': f'Insufficient stock. Available: {stock_qty}'}), 400
    
    # Check if item already exists in order
    cursor.execute('''
        SELECT * FROM order_items 
        WHERE order_id=? AND product_id=? AND product_type=?
    ''', (order_id, product_id, product_type))
    existing_item = cursor.fetchone()
    
    if existing_item:
        # Update quantity
        new_quantity = existing_item['quantity'] + quantity
        cursor.execute('''
            UPDATE order_items SET quantity=? WHERE item_id=?
        ''', (new_quantity, existing_item['item_id']))
    else:
        # Insert new item
        cursor.execute('''
            INSERT INTO order_items (order_id, product_id, product_name, product_type, quantity, price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (order_id, product_id, product_name, product_type, quantity, unit_price))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/order/<int:order_id>/remove_item/<int:item_id>', methods=['DELETE'])
def remove_order_item(order_id, item_id):
    """Remove item from order"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM order_items WHERE item_id=? AND order_id=?', (item_id, order_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/order/<int:order_id>/update_quantity', methods=['PUT'])
def update_item_quantity(order_id):
    """Update item quantity"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
        
    item_id = data.get('item_id')
    quantity = data.get('quantity')
    
    if item_id is None or quantity is None:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    if quantity > 0:
        cursor.execute('UPDATE order_items SET quantity=? WHERE item_id=?', (quantity, item_id))
    else:
        cursor.execute('DELETE FROM order_items WHERE item_id=?', (item_id,))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/order/<int:order_id>/update_snx_quantity', methods=['PUT'])
def update_snx_quantity(order_id):
    """Update SNX item quantity"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
        
    quantity = data.get('quantity', 0)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Find the SNX item in the order
    cursor.execute('''
        SELECT item_id FROM order_items 
        WHERE order_id=? AND product_name='SNX (Snacks)'
    ''', (order_id,))
    snx_item = cursor.fetchone()
    
    if snx_item:
        # Update existing SNX item
        cursor.execute('UPDATE order_items SET quantity=? WHERE item_id=?', (quantity, snx_item['item_id']))
    else:
        # Create SNX item if it doesn't exist
        cursor.execute('''
            INSERT INTO order_items (order_id, product_id, product_name, product_type, quantity, price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (order_id, 0, 'SNX (Snacks)', 'snacks', quantity, 10.00))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/order/<int:order_id>/checkout', methods=['POST'])
def checkout_order(order_id):
    """Complete order checkout - calculate bill and update inventory"""
    try:
        data = request.get_json()
        if not data:
            data = {}
        
        payment_method = data.get('payment_method', 'Cash')
    except Exception as e:
        return jsonify({'error': f'Invalid JSON data: {str(e)}'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get order items
    cursor.execute('SELECT * FROM order_items WHERE order_id=?', (order_id,))
    items = cursor.fetchall()
    
    # Calculate totals (no GST)
    subtotal = sum(item['quantity'] * item['price'] for item in items)
    final_amount = subtotal  # No GST calculation
    
    # Add SNX item to order_items if not already present
    cursor.execute('''
        SELECT * FROM order_items 
        WHERE order_id=? AND product_name='SNX (Snacks)'
    ''', (order_id,))
    snx_item = cursor.fetchone()
    
    if not snx_item:
        # Add SNX item with quantity 0
        cursor.execute('''
            INSERT INTO order_items (order_id, product_id, product_name, product_type, quantity, price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (order_id, 0, 'SNX (Snacks)', 'snacks', 0, 10.00))
    
    # Update inventory - deduct stock (skip SNX items)
    for item in items:
        if item['product_type'] == 'beer':
            cursor.execute('''
                UPDATE beer_inventory 
                SET stock_qty = stock_qty - ? 
                WHERE beer_id = ?
            ''', (item['quantity'], item['product_id']))
        elif item['product_type'] == 'other':
            cursor.execute('''
                UPDATE other_inventory 
                SET stock_qty = stock_qty - ? 
                WHERE product_id = ?
            ''', (item['quantity'], item['product_id']))
        # Skip SNX items from inventory deduction
    
    # Insert into sales (no GST)
    cursor.execute('''
        INSERT INTO sales (order_id, total_amount, tax_amount, final_amount, payment_method)
        VALUES (?, ?, ?, ?, ?)
    ''', (order_id, subtotal, 0, final_amount, payment_method))
    
    # Close order
    cursor.execute('UPDATE orders SET status=? WHERE order_id=?', ('Closed', order_id))
    
    # Free up table
    cursor.execute('SELECT table_id FROM orders WHERE order_id=?', (order_id,))
    table_id = cursor.fetchone()['table_id']
    cursor.execute('UPDATE tables SET status=? WHERE table_id=?', ('Free', table_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'subtotal': subtotal,
        'tax_amount': 0,
        'final_amount': final_amount
    })

@app.route('/api/reports/sales', methods=['GET'])
def get_sales_report():
    """Get daily sales report"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get sales for the date
    cursor.execute('''
        SELECT COUNT(*) as total_orders, 
               SUM(final_amount) as total_sales,
               SUM(tax_amount) as total_tax
        FROM sales
        WHERE DATE(sale_date) = ?
    ''', (date,))
    summary = dict(cursor.fetchone())
    
    # Get detailed sales
    cursor.execute('''
        SELECT s.*, o.order_type, t.table_name
        FROM sales s
        JOIN orders o ON s.order_id = o.order_id
        JOIN tables t ON o.table_id = t.table_id
        WHERE DATE(s.sale_date) = ?
        ORDER BY s.sale_date DESC
    ''', (date,))
    sales = [dict(row) for row in cursor.fetchall()]
    
    # Count items sold
    cursor.execute('''
        SELECT 
            SUM(CASE WHEN oi.product_type = 'beer' THEN oi.quantity ELSE 0 END) as beers_sold,
            SUM(CASE WHEN oi.product_type = 'other' THEN oi.quantity ELSE 0 END) as others_sold
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE DATE(o.created_at) = ?
    ''', (date,))
    items_count = dict(cursor.fetchone())
    
    conn.close()
    
    return jsonify({
        'summary': summary,
        'sales': sales,
        'items_count': items_count
    })

@app.route('/api/reports/inventory', methods=['GET'])
def get_inventory_report():
    """Get inventory status report"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get beer inventory with low stock flag
    cursor.execute('''
        SELECT *, 
               CASE WHEN stock_qty <= reorder_level THEN 1 ELSE 0 END as low_stock
        FROM beer_inventory
        ORDER BY beer_name
    ''')
    beers = [dict(row) for row in cursor.fetchall()]
    
    # Get other inventory with low stock flag
    cursor.execute('''
        SELECT *, 
               CASE WHEN stock_qty <= reorder_level THEN 1 ELSE 0 END as low_stock
        FROM other_inventory
        ORDER BY product_name
    ''')
    others = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'beers': beers,
        'others': others
    })

def generate_sales_report_pdf(year, month):
    """Generate monthly sales report PDF"""
    # Calculate date range for the month
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get sales summary for the month
    cursor.execute('''
        SELECT COUNT(*) as total_orders, 
               SUM(final_amount) as total_sales,
               SUM(tax_amount) as total_tax,
               AVG(final_amount) as avg_order_value
        FROM sales
        WHERE sale_date >= ? AND sale_date < ?
    ''', (start_date, end_date))
    summary = dict(cursor.fetchone())
    
    # Get daily sales breakdown
    cursor.execute('''
        SELECT DATE(sale_date) as sale_date,
               COUNT(*) as daily_orders,
               SUM(final_amount) as daily_sales
        FROM sales
        WHERE sale_date >= ? AND sale_date < ?
        GROUP BY DATE(sale_date)
        ORDER BY sale_date
    ''', (start_date, end_date))
    daily_sales = [dict(row) for row in cursor.fetchall()]
    
    # Get top products sold
    cursor.execute('''
        SELECT oi.product_name, oi.product_type,
               SUM(oi.quantity) as total_quantity,
               SUM(oi.quantity * oi.price) as total_revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN sales s ON o.order_id = s.order_id
        WHERE s.sale_date >= ? AND s.sale_date < ? AND oi.product_name != 'SNX (Snacks)'
        GROUP BY oi.product_name, oi.product_type
        ORDER BY total_revenue DESC
        LIMIT 20
    ''', (start_date, end_date))
    top_products = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, spaceAfter=30)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'], fontSize=14, spaceAfter=12)
    
    # Build PDF
    story = []
    
    # Title
    story.append(Paragraph(f"Monthly Sales Report - {start_date.strftime('%B %Y')}", title_style))
    story.append(Spacer(1, 12))
    
    # Summary
    story.append(Paragraph("Sales Summary", heading_style))
    summary_data = [
        ['Metric', 'Value'],
        ['Total Orders', str(summary['total_orders'] or 0)],
        ['Total Sales', f"₹{summary['total_sales'] or 0:.2f}"],
        ['Total Tax', f"₹{summary['total_tax'] or 0:.2f}"],
        ['Average Order Value', f"₹{summary['avg_order_value'] or 0:.2f}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[2.5*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Daily Sales Breakdown
    if daily_sales:
        story.append(Paragraph("Daily Sales Breakdown", heading_style))
        daily_data = [['Date', 'Orders', 'Total Sales']]
        for day in daily_sales:
            daily_data.append([
                day['sale_date'],
                str(day['daily_orders']),
                f"₹{day['daily_sales']:.2f}"
            ])
        
        daily_table = Table(daily_data, colWidths=[1.5*inch, 1*inch, 2*inch])
        daily_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9)
        ]))
        story.append(daily_table)
        story.append(Spacer(1, 20))
    
    # Top Products
    if top_products:
        story.append(Paragraph("Top Selling Products", heading_style))
        products_data = [['Product', 'Type', 'Quantity', 'Revenue']]
        for product in top_products:
            products_data.append([
                product['product_name'],
                product['product_type'].title(),
                str(product['total_quantity']),
                f"₹{product['total_revenue']:.2f}"
            ])
        
        products_table = Table(products_data, colWidths=[2*inch, 1*inch, 1*inch, 1.5*inch])
        products_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9)
        ]))
        story.append(products_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def generate_inventory_report_pdf():
    """Generate inventory report PDF"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get beer inventory
    cursor.execute('''
        SELECT *, 
               CASE WHEN stock_qty <= reorder_level THEN 'Low Stock' ELSE 'OK' END as status
        FROM beer_inventory
        ORDER BY beer_name
    ''')
    beers = [dict(row) for row in cursor.fetchall()]
    
    # Get other inventory
    cursor.execute('''
        SELECT *, 
               CASE WHEN stock_qty <= reorder_level THEN 'Low Stock' ELSE 'OK' END as status
        FROM other_inventory
        ORDER BY product_name
    ''')
    others = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, spaceAfter=30)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'], fontSize=14, spaceAfter=12)
    
    # Build PDF
    story = []
    
    # Title
    story.append(Paragraph(f"Inventory Report - {datetime.now().strftime('%B %d, %Y')}", title_style))
    story.append(Spacer(1, 12))
    
    # Low Stock Summary
    low_stock_beers = [beer for beer in beers if beer['status'] == 'Low Stock']
    low_stock_others = [other for other in others if other['status'] == 'Low Stock']
    
    story.append(Paragraph("Low Stock Summary", heading_style))
    low_stock_data = [
        ['Category', 'Items', 'Total Value'],
        ['Beer', str(len(low_stock_beers)), f"₹{sum(beer['stock_qty'] * beer['unit_price'] for beer in low_stock_beers):.2f}"],
        ['Other Products', str(len(low_stock_others)), f"₹{sum(other['stock_qty'] * other['unit_price'] for other in low_stock_others):.2f}"]
    ]
    
    low_stock_table = Table(low_stock_data, colWidths=[2*inch, 1.5*inch, 2*inch])
    low_stock_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(low_stock_table)
    story.append(Spacer(1, 20))
    
    # Beer Inventory
    if beers:
        story.append(Paragraph("Beer Inventory", heading_style))
        beer_data = [['Beer Name', 'Stock', 'Unit Price', 'Reorder Level', 'Status', 'Total Value']]
        
        for beer in beers:
            status_color = colors.red if beer['status'] == 'Low Stock' else colors.black
            beer_data.append([
                beer['beer_name'],
                str(beer['stock_qty']),
                f"₹{beer['unit_price']:.2f}",
                str(beer['reorder_level']),
                beer['status'],
                f"₹{(beer['stock_qty'] * beer['unit_price']):.2f}"
            ])
        
        beer_table = Table(beer_data, colWidths=[2*inch, 0.8*inch, 1*inch, 0.8*inch, 1*inch, 1*inch])
        beer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black)
        ]))
        
        # Color low stock rows
        for i, beer in enumerate(beers, 1):
            if beer['status'] == 'Low Stock':
                beer_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, i), (-1, i), colors.lightgrey)
                ]))
        
        story.append(beer_table)
        story.append(Spacer(1, 20))
    
    # Other Products Inventory
    if others:
        story.append(Paragraph("Other Products Inventory", heading_style))
        other_data = [['Product Name', 'Stock', 'Unit Price', 'Reorder Level', 'Status', 'Total Value']]
        
        for other in others:
            other_data.append([
                other['product_name'],
                str(other['stock_qty']),
                f"₹{other['unit_price']:.2f}",
                str(other['reorder_level']),
                other['status'],
                f"₹{(other['stock_qty'] * other['unit_price']):.2f}"
            ])
        
        other_table = Table(other_data, colWidths=[2*inch, 0.8*inch, 1*inch, 0.8*inch, 1*inch, 1*inch])
        other_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black)
        ]))
        
        # Color low stock rows
        for i, other in enumerate(others, 1):
            if other['status'] == 'Low Stock':
                other_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, i), (-1, i), colors.lightgrey)
                ]))
        
        story.append(other_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer

@app.route('/api/reports/sales/monthly_pdf', methods=['GET'])
def download_monthly_sales_pdf():
    """Download monthly sales report as PDF"""
    try:
        year = int(request.args.get('year', datetime.now().year))
        month = int(request.args.get('month', datetime.now().month))
        
        # Validate year and month
        if not (2020 <= year <= 2030) or not (1 <= month <= 12):
            return jsonify({'error': 'Invalid year or month'}), 400
        
        pdf_buffer = generate_sales_report_pdf(year, month)
        
        month_name = datetime(year, month, 1).strftime('%B_%Y')
        filename = f'sales_report_{month_name}.pdf'
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    except Exception as e:
        logging.error(f"Error generating sales PDF: {e}")
        return jsonify({'error': 'Failed to generate PDF'}), 500

@app.route('/api/reports/inventory/monthly_pdf', methods=['GET'])
def download_monthly_inventory_pdf():
    """Download monthly inventory report as PDF"""
    try:
        pdf_buffer = generate_inventory_report_pdf()
        
        current_date = datetime.now().strftime('%B_%Y')
        filename = f'inventory_report_{current_date}.pdf'
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    except Exception as e:
        logging.error(f"Error generating inventory PDF: {e}")
        return jsonify({'error': 'Failed to generate PDF'}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🍺 Beer Shop Management System - Starting Server")
    print("="*60)
    print(f"Server URL: http://{HOST}:{PORT}")
    print(f"Database: {DATABASE}")
    print(f"Debug Mode: {'ON' if DEBUG_MODE else 'OFF'}")
    print("="*60 + "\n")
    
    # Configure Flask to ignore changes in site-packages to reduce restarts
    extra_files = []
    if DEBUG_MODE:
        # Only watch project files, not site-packages
        extra_files = [os.path.abspath(f) for f in os.listdir('.') if f.endswith(('.py', '.html', '.css', '.js'))]
    
    app.run(debug=DEBUG_MODE, host=HOST, port=PORT, extra_files=extra_files)
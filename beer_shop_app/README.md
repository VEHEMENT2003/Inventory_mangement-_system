# 🍺 Beer Shop Management System

A complete beer shop billing and inventory management system built with Flask and SQLite.

## 🚀 Quick Start

1. **Start the application:**
   ```bash
   python app.py
   ```

2. **Open your browser:**
   ```
   http://127.0.0.1:5000
   ```

3. **Start taking orders:**
   - Click on any table to start an order
   - Add items by clicking the "Add" button
   - Complete checkout to generate bills

## ✨ Features

- **Table Management** - 6 tables + 1 parcel counter
- **Order Management** - Create, modify, and complete orders
- **Inventory Tracking** - Manage beer and other product stock
- **Billing System** - Generate and print bills with GST calculation
- **Reports** - Sales and inventory reports
- **Real-time Updates** - Live stock and order updates

## 🛠️ How to Use

### Taking Orders
1. Click on a table from the dashboard
2. Add items from the beer or other products tabs
3. Adjust quantities using +/- buttons
4. Select payment method
5. Click "Checkout & Print Bill"

### Managing Inventory
1. Go to "Inventory" page
2. Edit stock quantities, prices, and reorder levels
3. Low stock items are highlighted in red

### Viewing Reports
1. Go to "Reports" page
2. Select date for sales reports
3. View inventory status and low stock alerts

## 🔧 Troubleshooting

### If Add Button Doesn't Work:
1. Open browser console (F12)
2. Look for error messages
3. Check if `currentOrderId` is set
4. Verify API calls are being made

### If Items Don't Appear in Order:
1. Check browser console for JavaScript errors
2. Verify the order was created successfully
3. Refresh the page and try again

## 📁 Important Files

- `app.py` - Main Flask application
- `database.db` - SQLite database
- `templates/` - HTML templates
- `static/` - CSS and JavaScript files
- `test_add_button.html` - Test page for debugging

## 🗃️ Database

The system uses SQLite with the following tables:
- `tables` - Table management
- `orders` - Order information
- `order_items` - Items in each order
- `beer_inventory` - Beer products
- `other_inventory` - Other products
- `sales` - Completed sales

## ⚠️ Notes

- Debug mode is enabled for development
- For production, change `debug=True` to `debug=False` in app.py
- Database file is `database.db` - back it up regularly
- All static files are served locally

## 🎯 Testing

To test the add button functionality:
1. Open `test_add_button.html` in your browser
2. Click "Test Add Beer Item"
3. Check console for debug information

---

**Need Help?** Check the browser console (F12) for detailed error messages and debug information.
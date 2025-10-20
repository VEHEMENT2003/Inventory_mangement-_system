================================================================================
🍺 BEER SHOP BILLING AND INVENTORY MANAGEMENT SYSTEM
================================================================================

Version: 1.0
Author: Beer Shop Management Team
Last Updated: 2025

================================================================================
📋 TABLE OF CONTENTS
================================================================================
1. System Overview
2. Features
3. Installation Instructions
4. Quick Start Guide
5. Creating Executable (.exe)
6. Folder Structure
7. Database Information
8. Troubleshooting
9. Support

================================================================================
1. SYSTEM OVERVIEW
================================================================================
This is a complete offline billing and inventory management system designed
specifically for beer shops with dine-in and parcel services.

Key Capabilities:
- Manage 6 dine-in tables + 1 parcel counter
- Real-time inventory tracking for beers and other products
- Automatic stock deduction on order completion
- GST billing (10% tax)
- Daily sales and inventory reports
- Low stock warnings
- Completely offline operation

================================================================================
2. FEATURES
================================================================================

✅ DASHBOARD
- Visual display of all 6 tables and parcel counter
- Real-time status (Free/Occupied)
- Click-to-order functionality

✅ ORDER MANAGEMENT
- Separate tabs for Beers and Other Products
- Add/Remove items from order
- Quantity adjustment
- Running total with GST calculation
- Multiple payment methods (Cash/Card/UPI)
- Printable bill receipts

✅ INVENTORY MANAGEMENT
- Separate beer and other products inventory
- Edit stock quantities and prices
- Set reorder levels
- Low stock highlighting in red

✅ REPORTS
- Daily sales summary
- Detailed transaction history
- Inventory status report
- Low stock alerts
- Items sold count (beers vs others)

================================================================================
3. INSTALLATION INSTRUCTIONS
================================================================================

METHOD 1: Running with Python (Development)
--------------------------------------------
Prerequisites:
- Python 3.8 or higher installed
- pip (Python package installer)

Steps:
1. Extract all files maintaining the folder structure
2. Open Command Prompt/Terminal in the project folder
3. Install dependencies:
   pip install -r requirements.txt

4. Run the application:
   python app.py

5. Open browser and visit: http://127.0.0.1:5000


METHOD 2: Using start.bat (Easy Method)
-----------------------------------------
Prerequisites:
- Python 3.8 or higher installed

Steps:
1. Extract all files
2. Double-click "start.bat"
3. Application starts automatically and opens in browser


METHOD 3: Standalone Executable (No Python Required)
-----------------------------------------------------
Follow Section 5 below to create a standalone .exe file

================================================================================
4. QUICK START GUIDE
================================================================================

STEP 1: Starting the System
----------------------------
- Double-click "start.bat" file
- Wait 3 seconds for server to initialize
- Browser opens automatically at http://127.0.0.1:5000

STEP 2: Taking an Order
------------------------
1. Click on any FREE table on the dashboard
2. Select items from "Beers" or "Other Products" tabs
3. Click "Add" button to add items to order
4. Adjust quantities using +/- buttons
5. Select payment method
6. Click "Checkout & Print Bill"
7. Bill is displayed - click Print to print receipt

STEP 3: Managing Inventory
---------------------------
1. Click "Inventory" in navigation menu
2. Switch between "Beer Inventory" and "Other Products" tabs
3. Click "Edit" button on any item
4. Update stock quantity, price, or reorder level
5. Click "Save Changes"
6. Low stock items are highlighted in RED

STEP 4: Viewing Reports
------------------------
1. Click "Reports" in navigation menu
2. SALES REPORT:
   - Select date
   - Click "Load Report"
   - View summary cards and detailed transactions

3. INVENTORY REPORT:
   - View low stock items
   - Check current status of all products

================================================================================
5. CREATING EXECUTABLE (.exe)
================================================================================

To create a standalone .exe file that runs without Python:

STEP 1: Install PyInstaller
----------------------------
pip install pyinstaller

STEP 2: Create Executable
--------------------------
Run this command in the project folder:

pyinstaller --onefile --add-data "templates;templates" --add-data "static;static" --icon=beer.ico --name=BeerShopApp app.py

OR use the simplified version:

pyinstaller --onefile app.py

STEP 3: Locate Executable
--------------------------
- Executable will be created in "dist" folder
- Copy "dist/app.exe" or "dist/BeerShopApp.exe" to project root
- Ensure "templates", "static" folders are in same directory

STEP 4: Update start.bat (if needed)
-------------------------------------
Edit start.bat to point to correct .exe name:
start "" "dist\BeerShopApp.exe"

STEP 5: Distribution
---------------------
Package these items together:
- start.bat
- dist\BeerShopApp.exe (or app.exe)
- templates\ folder
- static\ folder
- database.db (will be created automatically if missing)

Users can now double-click start.bat on any Windows PC without Python!

================================================================================
6. FOLDER STRUCTURE
================================================================================

beer_shop_app/
│
├── app.py                      # Main Flask application
├── database.db                 # SQLite database (auto-created)
├── start.bat                   # Windows startup script
├── requirements.txt            # Python dependencies
├── README.txt                  # This file
│
├── static/                     # Static files (CSS, JS, Images)
│   ├── css/
│   │   ├── bootstrap.min.css  # Bootstrap framework (download separately)
│   │   └── custom.css         # Custom styles
│   ├── js/
│   │   ├── jquery.min.js      # jQuery library (download separately)
│   │   ├── bootstrap.bundle.min.js  # Bootstrap JS (download separately)
│   │   └── app.js             # Custom JavaScript
│   └── images/
│       ├── beer.ico           # Application icon
│       └── logo.png           # Shop logo (optional)
│
└── templates/                  # HTML templates
    ├── base.html              # Base template
    ├── index.html             # Dashboard
    ├── order.html             # Order management
    ├── inventory.html         # Inventory management
    └── reports.html           # Reports

================================================================================
7. DATABASE INFORMATION
================================================================================

Database Type: SQLite
File: database.db
Location: Project root directory

Tables:
-------
1. tables           - Stores table information (6 tables + 1 parcel)
2. orders           - Stores order headers
3. order_items      - Stores individual order items
4. beer_inventory   - Beer products and stock
5. other_inventory  - Other products (snacks, etc.)
6. sales            - Completed sales records

Default Seed Data:
------------------
Beers (8 types):
- Kingfisher Premium, Budweiser, Corona Extra, Heineken, 
  Tuborg, Carlsberg, Bira White, Hoegaarden

Other Products (8 types):
- Peanuts, Chips, Soda, Water Bottle, Chicken Wings, 
  French Fries, Paneer Tikka, Nachos

Database is automatically created with seed data on first run.
You can backup database.db file to preserve your data.

================================================================================
8. TROUBLESHOOTING
================================================================================

PROBLEM: Application won't start
SOLUTION:
- Ensure Python 3.8+ is installed
- Run: pip install -r requirements.txt
- Check if port 5000 is available (not used by another app)
- Try running: python app.py directly

PROBLEM: Browser doesn't open automatically
SOLUTION:
- Manually open browser and visit: http://127.0.0.1:5000
- Check if Flask server started (look for console messages)

PROBLEM: "Module not found" error
SOLUTION:
- Run: pip install Flask
- Or: pip install -r requirements.txt

PROBLEM: Database errors
SOLUTION:
- Delete database.db file (backup first!)
- Restart application - database will be recreated with seed data

PROBLEM: Stock not updating after order
SOLUTION:
- Ensure you clicked "Checkout & Print Bill" button
- Check if order status changed from "Open" to "Closed"
- Verify in inventory page if stock decreased

PROBLEM: PyInstaller executable not working
SOLUTION:
- Ensure templates and static folders are in same directory as .exe
- Use --add-data flag when creating executable
- Check console for error messages
- Try running app.py directly first to identify issues

PROBLEM: Port 5000 already in use
SOLUTION:
- Edit app.py, change last line to:
  app.run(debug=False, host='127.0.0.1', port=5001)
- Update start.bat to open http://127.0.0.1:5001

PROBLEM: Low stock warnings not showing
SOLUTION:
- Check reorder levels in inventory management
- Low stock = current stock <= reorder level
- Red highlighting appears automatically

================================================================================
9. SYSTEM REQUIREMENTS
================================================================================

Minimum Requirements:
---------------------
- Operating System: Windows 7/8/10/11
- RAM: 2 GB
- Disk Space: 100 MB
- Python: 3.8 or higher (for development)
- Browser: Chrome, Firefox, Edge, or Safari

Recommended:
------------
- RAM: 4 GB
- Dual-core processor
- Modern browser
- Screen resolution: 1366x768 or higher

================================================================================
10. USAGE TIPS
================================================================================

✅ Daily Operations:
- Start system at beginning of day
- Check inventory report for low stock items
- Restock items as needed
- Take orders throughout the day
- Generate sales report at end of day

✅ Inventory Management:
- Update stock when new supplies arrive
- Set appropriate reorder levels
- Monitor low stock warnings regularly
- Adjust prices as needed

✅ Billing:
- Always verify order before checkout
- Select correct payment method
- Print bills for customer records
- Keep digital backup of daily reports

✅ Data Backup:
- Regularly backup database.db file
- Store backup in safe location
- Test restore process periodically

================================================================================
11. KEYBOARD SHORTCUTS & TIPS
================================================================================

Navigation:
- Ctrl + Click on table = Open in new tab
- F5 = Refresh page
- Ctrl + P = Print (when bill is displayed)

General Tips:
- System auto-refreshes table status every 10 seconds
- Red items in inventory = Low stock warning
- All prices are in Indian Rupees (₹)
- GST is automatically calculated at 10%
- Orders are saved even if browser closes (before checkout)

================================================================================
12. OFFLINE LIBRARIES SETUP
================================================================================

IMPORTANT: For true offline functionality, you need to download these files
and place them in the static/ folder:

Download Bootstrap 5 CSS:
- Visit: https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css
- Save as: static/css/bootstrap.min.css

Download Bootstrap 5 JS:
- Visit: https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js
- Save as: static/js/bootstrap.bundle.min.js

Download jQuery:
- Visit: https://code.jquery.com/jquery-3.7.1.min.js
- Save as: static/js/jquery.min.js

Alternatively, use CDN links if internet is available:
- Edit base.html and replace local links with CDN links

================================================================================
13. SECURITY NOTES
================================================================================

🔒 This system is designed for LOCAL USE ONLY.

Security Considerations:
- Database is not encrypted
- No user authentication implemented
- Should not be exposed to internet
- Run only on trusted local networks
- Keep regular backups

For production use:
- Add user authentication
- Implement role-based access
- Use HTTPS
- Encrypt sensitive data
- Add audit logging

================================================================================
14. CUSTOMIZATION
================================================================================

Change Shop Name:
- Edit templates/base.html
- Find: "Beer Shop Management"
- Replace with your shop name

Add More Tables:
- Stop application
- Delete database.db
- Edit app.py init_db() function
- Add more table entries
- Restart application

Modify GST Rate:
- Edit app.py
- Find: tax_amount = subtotal * 0.10
- Change 0.10 to desired rate (e.g., 0.18 for 18%)
- Also update display text in templates

Change Currency:
- Edit all template files
- Replace ₹ with your currency symbol
- Update formatCurrency() in app.js

================================================================================
15. FREQUENTLY ASKED QUESTIONS
================================================================================

Q: Can I run this on multiple computers?
A: Yes, but each computer needs its own copy. Database is not shared.

Q: Can I access this from my mobile phone?
A: Yes! Connect phone to same WiFi and visit: http://[computer-ip]:5000

Q: How do I reset everything?
A: Delete database.db file and restart. Fresh database will be created.

Q: Can I add more products?
A: Yes, use Inventory page to edit. Or add via database directly.

Q: Is internet required?
A: No! System works completely offline once setup is complete.

Q: Can I change the port number?
A: Yes, edit app.py last line and update start.bat URL.

Q: How do I backup my data?
A: Simply copy the database.db file to a safe location.

Q: Can I use this on Mac/Linux?
A: Yes, but start.bat won't work. Run: python app.py directly.

================================================================================
16. VERSION HISTORY
================================================================================

Version 1.0 (2025)
- Initial release
- 6 tables + parcel functionality
- Beer and other products inventory
- Billing with GST
- Sales and inventory reports
- Offline operation

================================================================================
17. SUPPORT & CONTACT
================================================================================

For issues, suggestions, or customization requests:
- Email: support@beershop.local
- GitHub: (add your repository link)
- Documentation: This README file

================================================================================
18. LICENSE
================================================================================

This software is provided "as is" for use in beer shop operations.
Feel free to modify and customize for your needs.

================================================================================

Thank you for using Beer Shop Management System!
Enjoy streamlined operations and better inventory control.

🍺 Cheers! 🍺

================================================================================
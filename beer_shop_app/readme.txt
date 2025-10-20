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
- P
#!/usr/bin/env python3
"""
Database Cleanup Script for Beer Shop App
Run this script to clear specific data from the database
"""

import sqlite3
import os

DATABASE = 'database.db'

def clear_sales_data():
    """Clear all sales and order data"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    print("Clearing sales data...")
    cursor.execute('DELETE FROM sales')
    cursor.execute('DELETE FROM order_items')
    cursor.execute('DELETE FROM orders')
    cursor.execute('UPDATE tables SET status = "Free"')
    
    conn.commit()
    conn.close()
    print("✅ Sales data cleared!")

def clear_inventory_data():
    """Clear all inventory data"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    print("Clearing inventory data...")
    cursor.execute('DELETE FROM beer_inventory')
    cursor.execute('DELETE FROM other_inventory')
    
    conn.commit()
    conn.close()
    print("✅ Inventory data cleared!")

def reset_to_seed_data():
    """Reset database to original seed data"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    print("Resetting to seed data...")
    
    # Clear all data
    cursor.execute('DELETE FROM sales')
    cursor.execute('DELETE FROM order_items')
    cursor.execute('DELETE FROM orders')
    cursor.execute('DELETE FROM beer_inventory')
    cursor.execute('DELETE FROM other_inventory')
    cursor.execute('UPDATE tables SET status = "Free"')
    
    # Re-insert seed data
    # Tables
    tables_data = [
        ('Table 1', 'Free'), ('Table 2', 'Free'), ('Table 3', 'Free'),
        ('Table 4', 'Free'), ('Table 5', 'Free'), ('Table 6', 'Free'),
        ('Parcel', 'Free'), ('Parcel 2', 'Free')
    ]
    cursor.executemany('INSERT INTO tables (table_name, status) VALUES (?, ?)', tables_data)
    
    # Beer inventory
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
    
    # Other products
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
    print("✅ Database reset to seed data!")

def delete_database_file():
    """Completely delete the database file"""
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
        print("✅ Database file deleted! It will be recreated when you restart the app.")
    else:
        print("❌ Database file not found!")

def show_menu():
    """Show menu options"""
    print("\n" + "="*50)
    print("🗑️  BEER SHOP DATABASE CLEANUP")
    print("="*50)
    print("1. Clear sales data only")
    print("2. Clear inventory data only") 
    print("3. Reset to original seed data")
    print("4. Delete entire database file")
    print("5. Exit")
    print("="*50)

if __name__ == "__main__":
    while True:
        show_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            clear_sales_data()
        elif choice == '2':
            clear_inventory_data()
        elif choice == '3':
            reset_to_seed_data()
        elif choice == '4':
            confirm = input("⚠️  This will delete ALL data permanently! Continue? (y/N): ")
            if confirm.lower() == 'y':
                delete_database_file()
        elif choice == '5':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice! Please try again.")
        
        input("\nPress Enter to continue...")

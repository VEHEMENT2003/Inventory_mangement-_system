@echo off
title Raj beer shopee managment - Launcher
color 0A

echo.
echo  🍺 Raj beer shopee managment - Application Launcher
echo  =================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python first.
    echo.
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Check if Flask is installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo ❌ Flask not found! Installing Flask...
    pip install -r requirements.txt
    echo.
)

echo ✅ Flask is ready
echo.

REM Change to the application directory
cd /d "%~dp0"

echo 📁 Starting from: %CD%
echo.

REM Check if app.py exists
if not exist "app.py" (
    echo ❌ app.py not found in current directory!
    echo.
    pause
    exit /b 1
)

echo ✅ Application files found
echo.

echo 🚀 Starting Flask server...
echo ⏳ Please wait while the server starts...
echo.

REM Start the Flask application
start /b python app.py

REM Wait a moment for server to start
timeout /t 5 /nobreak >nul

echo ✅ Server started!
echo 🌐 Opening browser...
echo.

REM Open browser
start http://127.0.0.1:5000

echo 🎉 Raj beer shopee managment is now running!
echo 📍 URL: http://127.0.0.1:5000
echo.
echo 📋 Available Features:
echo    • Dashboard - View all tables
echo    • Order Management - Take orders and generate bills
echo    • Inventory Management - Manage beer and products
echo    • Reports - View sales and inventory reports
echo.
echo ⚠️  To stop the server: Close this window or press Ctrl+C
echo 🔄 To restart: Run this file again
echo.

REM Keep the window open
pause

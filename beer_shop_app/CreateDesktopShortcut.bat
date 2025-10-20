@echo off
REM Desktop Shortcut Script for Raj beer shopee managment
REM This creates a desktop shortcut for easy access

echo Creating desktop shortcut for Raj beer shopee managment...

REM Get the current directory
set "CURRENT_DIR=%~dp0"

REM Get the desktop path
set "DESKTOP=%USERPROFILE%\Desktop"

REM Create a batch file on desktop that launches the app
echo @echo off > "%DESKTOP%\Raj Beer Shopee.bat"
echo cd /d "%CURRENT_DIR%" >> "%DESKTOP%\Raj Beer Shopee.bat"
echo start "" "BeerShop.html" >> "%DESKTOP%\Raj Beer Shopee.bat"

echo.
echo ✅ Desktop shortcut created!
echo 📍 Location: %DESKTOP%\Raj Beer Shopee.bat
echo.
echo 🎉 You can now double-click "Raj Beer Shopee" on your desktop to start the app!
echo.

pause

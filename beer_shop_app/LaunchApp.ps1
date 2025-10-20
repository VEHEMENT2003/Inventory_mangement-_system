# Raj beer shopee managment - Application Launcher
# This script starts the Flask server and opens the browser

Write-Host "🍺 Raj beer shopee managment - Starting Application..." -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found! Please install Python first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if Flask is installed
try {
    python -c "import flask; print('Flask version:', flask.__version__)" 2>&1 | Out-Null
    Write-Host "✅ Flask is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Flask not found! Installing Flask..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

# Change to the application directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host "📁 Working directory: $scriptDir" -ForegroundColor Blue

# Check if app.py exists
if (Test-Path "app.py") {
    Write-Host "✅ Application files found" -ForegroundColor Green
} else {
    Write-Host "❌ app.py not found in current directory!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "🚀 Starting Flask server..." -ForegroundColor Yellow

# Start the Flask application
try {
    # Start the Flask app in background
    $job = Start-Job -ScriptBlock {
        Set-Location $using:scriptDir
        python app.py
    }
    
    Write-Host "⏳ Waiting for server to start..." -ForegroundColor Yellow
    
    # Wait for server to be ready
    $maxAttempts = 30
    $attempt = 0
    $serverReady = $false
    
    while ($attempt -lt $maxAttempts -and -not $serverReady) {
        Start-Sleep -Seconds 1
        try {
            $response = Invoke-WebRequest -Uri "http://127.0.0.1:5000" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                $serverReady = $true
            }
        } catch {
            # Server not ready yet
        }
        $attempt++
        Write-Host "." -NoNewline -ForegroundColor Yellow
    }
    
    if ($serverReady) {
        Write-Host ""
        Write-Host "✅ Server started successfully!" -ForegroundColor Green
        Write-Host "🌐 Opening browser..." -ForegroundColor Blue
        
        # Open browser
        Start-Process "http://127.0.0.1:5000"
        
        Write-Host ""
        Write-Host "🎉 Raj beer shopee managment is now running!" -ForegroundColor Green
        Write-Host "📍 URL: http://127.0.0.1:5000" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "📋 Available Features:" -ForegroundColor Yellow
        Write-Host "   • Dashboard - View all tables" -ForegroundColor White
        Write-Host "   • Order Management - Take orders and generate bills" -ForegroundColor White
        Write-Host "   • Inventory Management - Manage beer and products" -ForegroundColor White
        Write-Host "   • Reports - View sales and inventory reports" -ForegroundColor White
        Write-Host ""
        Write-Host "⚠️  To stop the server: Press Ctrl+C or close this window" -ForegroundColor Red
        Write-Host "🔄 To restart: Run this script again" -ForegroundColor Blue
        
        # Keep the script running
        try {
            Wait-Job $job
        } catch {
            Write-Host "Server stopped." -ForegroundColor Yellow
        }
        
    } else {
        Write-Host ""
        Write-Host "❌ Server failed to start within 30 seconds" -ForegroundColor Red
        Write-Host "Please check for errors and try again" -ForegroundColor Red
        Stop-Job $job -ErrorAction SilentlyContinue
        Remove-Job $job -ErrorAction SilentlyContinue
    }
    
} catch {
    Write-Host "❌ Error starting server: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Please check your Python installation and try again" -ForegroundColor Red
}

Write-Host ""
Read-Host "Press Enter to exit"

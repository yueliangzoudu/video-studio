@echo off
chcp 65001 >nul 2>&1

echo ========================================
echo    Xianyu AI Bridge Server
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.11+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Check .env file
if not exist ".env" (
    echo [ERROR] .env file not found!
    echo Please make sure .env file is in the same folder.
    echo.
    pause
    exit /b 1
)

findstr /C:"COZE_API_TOKEN=" .env >nul 2>&1
if errorlevel 1 (
    echo [ERROR] .env file not configured!
    echo Please open .env and fill in your COZE_API_TOKEN.
    echo.
    pause
    exit /b 1
)

echo [OK] .env file found
echo.

REM Install dependencies
echo [INFO] Installing dependencies...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies!
    echo.
    pause
    exit /b 1
)

echo [OK] Dependencies installed
echo.

REM Start server
echo [INFO] Starting bridge server...
echo.
echo After startup, visit: http://127.0.0.1:9090/health
echo.
echo Press Ctrl+C to stop.
echo ========================================
echo.

python coze_bridge.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo [ERROR] Server failed to start!
    echo ========================================
    pause
)

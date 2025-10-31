@echo off
echo ========================================
echo Math Textbook Agent - Windows Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip

echo [4/5] Installing dependencies...
pip install -r requirements.txt

echo [5/5] Running installation test...
python test_installation.py

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To use the agent:
echo   1. Run: venv\Scripts\activate
echo   2. Then: python textbook_interface.py --demo
echo.
echo To start the web interface:
echo   1. Run: pip install flask flask-cors
echo   2. Then: python web_interface.py
echo   3. Open: http://localhost:5000
echo.
pause

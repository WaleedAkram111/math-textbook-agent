#!/bin/bash

echo "========================================"
echo "Math Textbook Agent - Unix Setup"
echo "========================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org"
    exit 1
fi

echo "[1/5] Creating virtual environment..."
python3 -m venv venv

echo "[2/5] Activating virtual environment..."
source venv/bin/activate

echo "[3/5] Upgrading pip..."
pip install --upgrade pip

echo "[4/5] Installing dependencies..."
pip install -r requirements.txt

echo "[5/5] Running installation test..."
python test_installation.py

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To use the agent:"
echo "  1. Run: source venv/bin/activate"
echo "  2. Then: python textbook_interface.py --demo"
echo ""
echo "To start the web interface:"
echo "  1. Run: pip install flask flask-cors"
echo "  2. Then: python web_interface.py"
echo "  3. Open: http://localhost:5000"
echo ""

#!/bin/bash
# Force Python 3.11 build script

echo "Setting Python version to 3.11.5..."
export PYTHON_VERSION=3.11.5

echo "Creating Python 3.11 virtual environment..."
python3.11 -m venv .venv
source .venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip

echo "Installing dependencies..."
cd backend
pip install -r requirements.txt

echo "Build completed successfully!" 
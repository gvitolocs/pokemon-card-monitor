#!/bin/bash
# Clean build script for Render

echo "Cleaning previous installation..."
rm -rf .venv
rm -rf __pycache__
rm -rf */__pycache__

echo "Creating fresh virtual environment..."
python3.11 -m venv .venv
source .venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Build completed successfully!" 
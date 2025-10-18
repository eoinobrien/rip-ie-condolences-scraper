#!/bin/bash
# Setup script for RIP.ie Condolence Scraper

echo "Setting up RIP.ie Condolence Scraper..."

# Create virtual environment
python -m venv venv

# Activate virtual environment (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -e .

echo "Setup complete! You can now use the tool with:"
echo "rip-scraper \"https://rip.ie/death-notice/your-obituary-url\""
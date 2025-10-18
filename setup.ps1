# Setup script for RIP.ie Condolence Scraper (Windows PowerShell)

Write-Host "Setting up RIP.ie Condolence Scraper..." -ForegroundColor Green

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -e .

Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "You can now use the tool with:" -ForegroundColor Yellow
Write-Host 'rip-scraper "https://rip.ie/death-notice/your-obituary-url"' -ForegroundColor Cyan
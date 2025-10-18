# RIP.ie Condolence Scraper - Quick Start
# This script activates the virtual environment for easy tool usage

# Activate the virtual environment
& ".\venv\Scripts\Activate.ps1"

Write-Host "RIP.ie Condolence Scraper environment activated!" -ForegroundColor Green
Write-Host ""
Write-Host "Usage examples:" -ForegroundColor Yellow
Write-Host 'python -m rip_scraper "https://rip.ie/death-notice/your-obituary-url"' -ForegroundColor Cyan
Write-Host 'python -m rip_scraper -f csv -a "https://rip.ie/death-notice/your-obituary-url"' -ForegroundColor Cyan
Write-Host ""
Write-Host "Type 'python -m rip_scraper --help' for full options" -ForegroundColor Yellow
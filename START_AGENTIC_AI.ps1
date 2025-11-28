# AGENTIC AI MISINFORMATION DETECTOR - QUICK START SCRIPT

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  AGENTIC AI MISINFORMATION DETECTOR - QUICK START" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/4] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python is not installed!" -ForegroundColor Red
    Write-Host "  Please install Python 3.8+ from https://www.python.org" -ForegroundColor Red
    pause
    exit 1
}

Write-Host ""
Write-Host "[2/4] Installing dependencies..." -ForegroundColor Yellow
pip install -q flask flask-cors requests beautifulsoup4 lxml pillow python-dotenv
Write-Host "✓ Dependencies installed" -ForegroundColor Green

Write-Host ""
Write-Host "[3/4] Checking for Groq API key..." -ForegroundColor Yellow
if ([string]::IsNullOrEmpty($env:GROQ_API_KEY)) {
    Write-Host "⚠ GROQ_API_KEY not set!" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Get your FREE API key from: https://console.groq.com" -ForegroundColor Cyan
    Write-Host "Then run: `$env:GROQ_API_KEY = 'your_key_here'" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Server will start in FALLBACK mode (pattern-based analysis)" -ForegroundColor Yellow
    Write-Host ""
    pause
} else {
    Write-Host "✓ API key is configured" -ForegroundColor Green
}

Write-Host ""
Write-Host "[4/4] Starting Agentic AI server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  Server starting on https://localhost:5000" -ForegroundColor Green
Write-Host "" -ForegroundColor Cyan
Write-Host "  Next steps:" -ForegroundColor Cyan
Write-Host "  1. Open Chrome: chrome://extensions/" -ForegroundColor White
Write-Host "  2. Enable 'Developer mode' (top-right toggle)" -ForegroundColor White
Write-Host "  3. Click 'Load unpacked'" -ForegroundColor White
Write-Host "  4. Select folder: $(Get-Location)\extension" -ForegroundColor White
Write-Host "  5. Start browsing!" -ForegroundColor White
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

python agentic_server.py

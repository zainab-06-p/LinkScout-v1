# VERIFIED SERVER STARTUP SCRIPT
# Run this in Windows PowerShell (NOT VS Code terminal)

Write-Host "============================================================"
Write-Host "AI FACT CHECKER SERVER - VERIFIED STARTUP" -ForegroundColor Green
Write-Host "============================================================"
Write-Host ""

# Change to project directory
Set-Location "D:\mis"

# Activate virtual environment
Write-Host "[1/5] Activating Python 3.11 environment..." -ForegroundColor Yellow
& "D:\mis\.venv\Scripts\Activate.ps1"

# Verify new code is loaded
Write-Host "[2/5] Verifying NEW AI analysis code is loaded..." -ForegroundColor Yellow
$serverContent = Get-Content "server.py" -Raw
if ($serverContent -like "*Let me break down what I'm reading here*") {
    Write-Host "VERIFIED: NEW humanized AI analysis code FOUND!" -ForegroundColor Green
} else {
    Write-Host "ERROR: OLD code detected!" -ForegroundColor Red
    exit 1
}

if ($serverContent -like "*generate_ai_opinion_and_research*") {
    Write-Host "VERIFIED: generate_ai_opinion_and_research() function FOUND!" -ForegroundColor Green
} else {
    Write-Host "ERROR: Function missing!" -ForegroundColor Red
    exit 1
}

if ($serverContent -like "*ai_opinion_research = generate_ai_opinion_and_research(*") {
    Write-Host "VERIFIED: NEW AI analysis IS BEING CALLED!" -ForegroundColor Green
} else {
    Write-Host "ERROR: Function not being called!" -ForegroundColor Red
    exit 1
}

# Check extension
Write-Host "[3/5] Verifying extension code..." -ForegroundColor Yellow
$popupContent = Get-Content "extension\popup.js" -Raw
if ($popupContent -like "*result.ai_opinion*") {
    Write-Host "VERIFIED: Extension WILL display ai_opinion!" -ForegroundColor Green
} else {
    Write-Host "ERROR: Extension not checking ai_opinion!" -ForegroundColor Red
    exit 1
}

# Kill old servers
Write-Host "[4/5] Stopping old server instances..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -eq "python"} | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Write-Host "Old servers stopped" -ForegroundColor Green

# Start server
Write-Host "[5/5] Starting server with NEW AI analysis..." -ForegroundColor Yellow
Write-Host ""
Write-Host "============================================================"
Write-Host "ALL CHECKS PASSED - SERVER STARTING NOW!" -ForegroundColor Green
Write-Host "============================================================"
Write-Host ""
Write-Host "Please wait 60-90 seconds for AI models to load..." -ForegroundColor Yellow
Write-Host "Server will start on https://localhost:8002" -ForegroundColor Cyan
Write-Host "Health: http://localhost:5000/api/v1/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "============================================================"
Write-Host "AFTER SERVER STARTS:" -ForegroundColor Yellow
Write-Host "1. Reload Chrome extension (chrome://extensions/)" -ForegroundColor White
Write-Host "2. Go to any news article" -ForegroundColor White
Write-Host "3. Click extension and click Current Page button" -ForegroundColor White
Write-Host "4. See your NEW detailed AI analysis!" -ForegroundColor White
Write-Host "============================================================"
Write-Host ""

# Start server
& "D:\mis\.venv\Scripts\python.exe" "server.py"

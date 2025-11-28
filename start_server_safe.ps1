# AI Misinformation Detector Server - Safe Mode with Auto-Restart
Write-Host "========================================" -ForegroundColor Green
Write-Host " AI SERVER - AUTO-RESTART MODE" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

while ($true) {
    try {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Starting server..." -ForegroundColor Cyan
        & "D:\mis\.venv\Scripts\python.exe" "agentic_server.py"
    }
    catch {
        Write-Host ""
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Server crashed: $_" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Server stopped! Restarting in 5 seconds..." -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to exit" -ForegroundColor Gray
    Start-Sleep -Seconds 5
}

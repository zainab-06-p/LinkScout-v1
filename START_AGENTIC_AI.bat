@echo off
echo ================================================================
echo   AGENTIC AI MISINFORMATION DETECTOR - QUICK START
echo ================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing dependencies...
pip install -q flask flask-cors requests beautifulsoup4 lxml pillow

echo.
echo [3/4] Checking for Groq API key...
if "%GROQ_API_KEY%"=="" (
    echo [WARNING] GROQ_API_KEY not set!
    echo.
    echo Get your FREE API key from: https://console.groq.com
    echo Then run: set GROQ_API_KEY=your_key_here
    echo.
    echo Server will start in FALLBACK mode pattern-based analysis
    echo.
    pause
) else (
    echo [OK] API key is configured
)

echo.
echo [4/4] Starting Agentic AI server...
echo.
echo ================================================================
echo   Server starting on https://localhost:5000
echo   
echo   Next steps:
echo   1. Open Chrome: chrome://extensions/
echo   2. Enable "Developer mode"
echo   3. Click "Load unpacked"
echo   4. Select folder: %~dp0extension
echo   5. Start browsing!
echo ================================================================
echo.

python agentic_server.py

pause

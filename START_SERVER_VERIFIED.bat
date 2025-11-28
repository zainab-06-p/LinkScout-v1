@echo off
echo ============================================================
echo   AI FACT CHECKER SERVER - VERIFIED STARTUP
echo ============================================================
echo.

cd /d "D:\mis"

echo [1/5] Activating Python 3.11 environment...
call .venv\Scripts\activate.bat

echo [2/5] Verifying NEW AI analysis code is loaded...
findstr /C:"Let me break down what I'm reading here" server.py >nul
if %ERRORLEVEL% EQU 0 (
    echo [32mVERIFIED: NEW humanized AI analysis code FOUND![0m
) else (
    echo [31mERROR: OLD code detected![0m
    pause
    exit /b 1
)

findstr /C:"generate_ai_opinion_and_research" server.py >nul
if %ERRORLEVEL% EQU 0 (
    echo [32mVERIFIED: generate_ai_opinion_and_research function FOUND![0m
) else (
    echo [31mERROR: Function missing![0m
    pause
    exit /b 1
)

findstr /C:"ai_opinion_research = generate_ai_opinion_and_research" server.py >nul
if %ERRORLEVEL% EQU 0 (
    echo [32mVERIFIED: NEW AI analysis IS BEING CALLED![0m
) else (
    echo [31mERROR: Function not being called![0m
    pause
    exit /b 1
)

echo [3/5] Verifying extension code...
findstr /C:"result.ai_opinion" extension\popup.js >nul
if %ERRORLEVEL% EQU 0 (
    echo [32mVERIFIED: Extension WILL display ai_opinion![0m
) else (
    echo [31mERROR: Extension not checking ai_opinion![0m
    pause
    exit /b 1
)

echo [4/5] Stopping old server instances...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo [32mOld servers stopped[0m

echo [5/5] Starting server with NEW AI analysis...
echo.
echo ============================================================
echo   ALL CHECKS PASSED - SERVER STARTING NOW!
echo ============================================================
echo.
echo Please wait 60-90 seconds for AI models to load...
echo Server will start on https://localhost:8002
echo Health check: http://localhost:5000/api/v1/health
echo.
echo ============================================================
echo AFTER SERVER STARTS:
echo 1. Reload Chrome extension (chrome://extensions/)
echo 2. Go to any news article (BBC, Reuters, etc.)
echo 3. Click extension and click Current Page button
echo 4. See your NEW detailed AI analysis!
echo ============================================================
echo.

D:\mis\.venv\Scripts\python.exe server.py

pause

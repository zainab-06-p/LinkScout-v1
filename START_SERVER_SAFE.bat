@echo off
title AI Misinformation Detector Server (Safe Mode)
color 0A

echo ========================================
echo  AI SERVER - AUTO-RESTART MODE
echo ========================================
echo.

:RESTART
echo [%TIME%] Starting server...
D:\mis\.venv\Scripts\python.exe agentic_server.py

echo.
echo [%TIME%] Server stopped! Restarting in 5 seconds...
echo Press Ctrl+C to exit
timeout /t 5
goto RESTART

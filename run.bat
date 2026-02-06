@echo off
title WolfEye Sentinel - Launcher 🐺
color 0B

echo ===================================================
echo      STARTING WOLFEYE SENTINEL SYSTEM...
echo ===================================================
echo.

:: Check if venv exists
if not exist ".venv" (
    echo [ERROR] Virtual Environment not found! 
    echo Please run 'setup.bat' first.
    pause
    exit /b
)

echo [*] Launching Backend API...
start "WolfEye Backend (API)" cmd /k "call .venv\Scripts\activate && uvicorn app.main:app --reload"

echo [*] Launching Packet Sniffer...
start "WolfEye Sniffer (Capture)" cmd /k "call .venv\Scripts\activate && python -m app.sniffer"

echo [*] Launching Anomaly Detector...
start "WolfEye Detector (AI)" cmd /k "call .venv\Scripts\activate && python -m app.detector"

echo [*] Launching Dashboard...
start "WolfEye Dashboard (Streamlit)" cmd /k "call .venv\Scripts\activate && 


echo.
echo ===================================================
echo    ALL SYSTEMS LIVE! 🚀
echo ===================================================
echo.
echo * Four (4) new windows have opened.
echo * Do not close them while using the tool.
echo * Press any key to exit this launcher...
pause >nul
@echo off
title WolfEye Sentinel - Auto Setup 🐺
color 0A

echo ===================================================
echo    WOLFEYE SENTINEL - ENVIRONMENT SETUP
echo ===================================================
echo.

:: 1. Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ and try again.
    pause
    exit /b
)

:: 2. Create Virtual Environment
if not exist ".venv" (
    echo [*] Creating Virtual Environment (.venv)...
    python -m venv .venv
) else (
    echo [*] Virtual Environment already exists.
)

:: 3. Activate and Install
echo [*] Activating Environment and Installing Dependencies...
call .venv\Scripts\activate

:: Upgrade pip first
python -m pip install --upgrade pip

:: Install specific libraries needed for WolfEye
echo [*] Installing Core Libraries...
pip install fastapi uvicorn sqlalchemy scapy pandas numpy requests plotly streamlit

echo.
echo ===================================================
echo    SETUP COMPLETE! 🐺
echo ===================================================
echo.
echo To run the system, use the 3 terminals method or create a 'start.bat'.
echo.
pause
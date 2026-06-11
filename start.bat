@echo off
:: Self-elevate the batch file before doing anything else
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator Privileges...
    powershell -Command "Start-Process '%~s0' -Verb RunAs"
    exit /b
)

:: Now running as Administrator
cd /d "%~dp0"

echo Starting Lenovo LOQ Keyboard Effects UI via Absolute VENV Path...
"%~dp0.venv\Scripts\python.exe" ui.py

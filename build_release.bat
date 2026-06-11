@echo off
cd /d "%~dp0"
echo ============================================
echo   Starlight Syncs - Build Script
echo   Developed by starlightmii
echo ============================================
echo.

echo [1/4] Activating Virtual Environment...
call .venv\Scripts\activate.bat

echo [2/4] Installing build dependencies...
pip install pyinstaller --quiet

echo [3/4] Cleaning previous builds...
if exist "dist\Starlight Syncs" rmdir /s /q "dist\Starlight Syncs"
if exist "build" rmdir /s /q "build"
if exist "Starlight_Syncs.spec" del /f "Starlight_Syncs.spec"

echo [4/4] Building Starlight Syncs...
echo.

pyinstaller ^
    --noconfirm ^
    --onedir ^
    --windowed ^
    --uac-admin ^
    --name "Starlight Syncs" ^
    --add-data "keyboard_effects.py;." ^
    --add-data "config.json;." ^
    --hidden-import=wmi ^
    --hidden-import=pythoncom ^
    --hidden-import=win32gui ^
    --hidden-import=win32con ^
    --hidden-import=win32api ^
    --hidden-import=win32com ^
    --hidden-import=keyboard ^
    --hidden-import=pystray ^
    --hidden-import=PIL ^
    --hidden-import=PIL._tkinter_finder ^
    --hidden-import=soundcard ^
    --hidden-import=numpy ^
    --hidden-import=psutil ^
    --collect-all=wmi ^
    --collect-all=keyboard ^
    --collect-all=pystray ^
    --collect-all=soundcard ^
    ui.py

echo.

if exist "dist\Starlight Syncs\Starlight Syncs.exe" (
    echo ============================================
    echo   BUILD SUCCESSFUL!
    echo ============================================
    echo.
    echo   Your app is ready at:
    echo   dist\Starlight Syncs\
    echo.
    echo   Run "Starlight Syncs.exe" as Administrator
    echo   to start the keyboard effects controller.
    echo.
    echo   Developed by starlightmii
    echo ============================================
) else (
    echo ============================================
    echo   BUILD FAILED - Check errors above
    echo ============================================
)

pause

@echo off
cd /d "%~dp0"
echo Connecting to Virtual Environment...
call .venv\Scripts\activate.bat

echo Verifying build dependencies...
pip install pyinstaller

echo.
echo Building Lenovo LOQ Keyboard Effects Toolkit into a portable executable...
echo This will pack everything so it runs standalone and automatically requests Administrator rights.
echo.

pyinstaller --noconfirm --onedir --windowed --uac-admin --name "LOQ_Keyboard_Effects" ui.py

echo.
echo ----------------------------------------------------
echo Build Complete! 
echo Your shiny new App is located inside the 'dist' folder.
echo You can zip the 'dist\LOQ_Keyboard_Effects' folder and share it!
echo ----------------------------------------------------
pause

@echo off
echo ============================================================
echo   Lenovo LOQ Healing Light Test (WMI)
echo ============================================================
echo.
echo Testing exact method signature from Legion Toolkit source:
echo   Set_Lighting_Current_Status(Lighting_ID, Current_State_Type, Current_Brightness_Level)
echo   Namespace: root\WMI
echo.
echo This will test brightness levels: 0 -> 50 -> 100 -> 0
echo Watch your keyboard backlight!
echo.
timeout /t 3 >nul

powershell -ExecutionPolicy Bypass -Command "
Add-Type -AssemblyName System.Runtime.InteropServices
Write-Host ''
Write-Host '[*] Running healing light test...' -ForegroundColor Cyan
& 'C:\Users\panka\Documents\.venv\Scripts\python.exe' 'C:\Users\panka\Documents\keyboard_breathing\healing_light_test.py'
if ($LASTEXITCODE -eq 0) {
    Write-Host '' -ForegroundColor Green
    Write-Host '[OK] Test completed.' -ForegroundColor Green
} else {
    Write-Host '' -ForegroundColor Red
    Write-Host '[X] Test failed or interrupted.' -ForegroundColor Red
}
Write-Host ''
Write-Host 'Did you see the keyboard brightness change?' -ForegroundColor Yellow
Write-Host 'If yes: WMI works! We can build the breathing effect.'
Write-Host 'If no: Check hid_scan.bat for HID device.'
"
pause

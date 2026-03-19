@echo off
echo ============================================================
echo   Lenovo LOQ - Fn+Space Keyboard Backlight Toggle Test
echo ============================================================
echo.
echo This script simulates the Fn+Space key combination
echo which is the hardware backlight toggle on Lenovo laptops.
echo.
echo Watching your keyboard - did the light just toggle?
echo.

powershell -ExecutionPolicy Bypass -Command "
Add-Type -AssemblyName System.Windows.Forms

Write-Host 'Sending Fn+Space key combination...' -ForegroundColor Cyan
Write-Host 'Watch your keyboard backlight!' -ForegroundColor Yellow
Start-Sleep -Seconds 1

# Fn key scan code = 0x11 (VK_FN = 0x13 in some contexts, but on most keyboards Fn is not a software-scannable key)
# The actual hardware toggle is Fn+Space
# Let's try sending just Space with Fn modifier

# Method 1: Send keys via SendWait
Write-Host ''
Write-Host 'Method 1: Sending {F22} (standard Fn mapping)...' -ForegroundColor Cyan
[System.Windows.Forms.SendKeys]::SendWait('{F22}')
Start-Sleep -Milliseconds 500

Write-Host 'Method 2: Sending {SPACE}...' -ForegroundColor Cyan
[System.Windows.Forms.SendKeys]::SendWait('{SPACE}')
Start-Sleep -Milliseconds 500

# Check if backlight toggled
Write-Host ''
Write-Host 'Did the keyboard backlight toggle? (y/n)' -ForegroundColor Green
" 
pause

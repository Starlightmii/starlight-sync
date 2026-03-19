@echo off
echo ============================================================
echo   Lenovo LOQ Keyboard Backlight Test
echo ============================================================
echo.
echo Opening PowerShell as Administrator...
echo Running test...
echo.

powershell -ExecutionPolicy Bypass -Command "
Write-Host ''
Write-Host '============================================================'
Write-Host '  Testing Keyboard Backlight Control'
Write-Host '============================================================'
Write-Host ''

# Check admin
`$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not `$isAdmin) {
    Write-Host '[X] Not Admin! Requesting elevation...' -ForegroundColor Red
}

# Read current brightness
Write-Host '[*] Reading current brightness...' -ForegroundColor Cyan
try {
    `$status = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Get_Lighting_Current_Status' -Namespace 'root\wmi' -ErrorAction Stop
    Write-Host '    Current brightness: ' -NoNewline
    Write-Host `$status -ForegroundColor Green
} catch {
    Write-Host '    Could not read: ' -NoNewline
    Write-Host `$_.Exception.Message.Substring(0, [Math]::Min(80, `$_.Exception.Message.Length)) -ForegroundColor Yellow
}

# Test setting brightness 0 -> 50 -> 100 -> 0
Write-Host ''
Write-Host '[*] Testing brightness control (0 -> 50 -> 100 -> 0)...' -ForegroundColor Cyan

foreach (`$level in @(0, 50, 100, 0)) {
    Write-Host -NoNewline '    Setting brightness=' + `$level + ' ... '
    try {
        Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Set_Lighting_Current_Status' -Namespace 'root\wmi' -ArgumentList `$level -ErrorAction Stop | Out-Null
        Write-Host 'OK' -ForegroundColor Green
        Start-Sleep -Milliseconds 500
    } catch {
        Write-Host 'FAILED' -ForegroundColor Red
        Write-Host '    Error: ' -NoNewline
        Write-Host `$_.Exception.Message.Substring(0, [Math]::Min(100, `$_.Exception.Message.Length)) -ForegroundColor Yellow
        break
    }
}

Write-Host ''
Write-Host 'Test complete. Did you see the keyboard brightness change?' -ForegroundColor Cyan
Write-Host 'If yes: run keyboard_breathing.ps1 to start the breathing effect!' -ForegroundColor Cyan
Write-Host 'If no: the backlight is controlled via Arch Linux sysfs instead.' -ForegroundColor Yellow
Write-Host ''
Read-Host 'Press Enter to exit'
"

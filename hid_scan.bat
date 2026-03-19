@echo off
echo ============================================================
echo   Lenovo LOQ - HID Keyboard Device Scanner
echo ============================================================
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '=== HID devices with VID_048D ===' -ForegroundColor Cyan
Get-WmiObject -Class Win32_PnPSignedDriver | Where-Object { `$_.DeviceID -match 'VID_048D' } |
    ForEach-Object {
        Write-Host '  Device: ' + `$_.DeviceName -ForegroundColor Green
        Write-Host '  ID:     ' + `$_.DeviceID
        Write-Host ''
    }

Write-Host '=== WMI test: root\\WMI namespace ===' -ForegroundColor Cyan
try {
    `$r = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Get_Lighting_Current_Status' -Namespace 'root\\WMI' -ArgumentList 1 -ErrorAction Stop
    Write-Host '  Get_Lighting_Current_Status(1) = ' + `$r -ForegroundColor Green
} catch {
    Write-Host '  Error: ' + `$_.Exception.Message.Substring(0, 80)
}
"
echo.
echo Done.
pause

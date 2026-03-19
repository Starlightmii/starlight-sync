@echo off
echo ============================================================
echo   Lenovo LOQ - Corrected WMI Test (root\WMI)
echo ============================================================
echo.
echo Using exact method signature from Legion Toolkit source:
echo   Namespace: root\WMI (not root\wmi)
echo   Method: Set_Lighting_Current_Status(Lighting_ID, Current_State_Type, Current_Brightness_Level)
echo.

powershell -ExecutionPolicy Bypass -Command "
Write-Host '[1] Testing Get_Lighting_Current_Status(1) on root\\WMI...' -ForegroundColor Cyan
try {
    `$r = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Get_Lighting_Current_Status' -Namespace 'root\\WMI' -ArgumentList 1 -ErrorAction Stop
    Write-Host '  Result type: ' + `$r.GetType().FullName -ForegroundColor Green
    Write-Host '  Result: ' + `$r -ForegroundColor Green
} catch {
    Write-Host '  Error: ' + `$_.Exception.Message.Substring(0, 100) -ForegroundColor Red
}

Write-Host ''
Write-Host '[2] Testing Set_Lighting_Current_Status with 3 named params...' -ForegroundColor Cyan
Write-Host '  Params: Lighting_ID=1, Current_State_Type=0, Current_Brightness_Level=0'
try {
    `$r = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Set_Lighting_Current_Status' `
        -Namespace 'root\\WMI' `
        -ArgumentList 1, 0, 0 `
        -ErrorAction Stop
    Write-Host '  Result: ' + `$r -ForegroundColor Green
} catch {
    Write-Host '  Error: ' + `$_.Exception.Message.Substring(0, 100) -ForegroundColor Red
}

Write-Host ''
Write-Host '[3] Testing Set with brightness=50...' -ForegroundColor Cyan
try {
    `$r = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Set_Lighting_Current_Status' `
        -Namespace 'root\\WMI' `
        -ArgumentList 1, 0, 50 `
        -ErrorAction Stop
    Write-Host '  Result: ' + `$r -ForegroundColor Green
} catch {
    Write-Host '  Error: ' + `$_.Exception.Message.Substring(0, 100) -ForegroundColor Red
}

Write-Host ''
Write-Host '[4] Testing Set with brightness=100...' -ForegroundColor Cyan
try {
    `$r = Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Set_Lighting_Current_Status' `
        -Namespace 'root\\WMI' `
        -ArgumentList 1, 0, 100 `
        -ErrorAction Stop
    Write-Host '  Result: ' + `$r -ForegroundColor Green
} catch {
    Write-Host '  Error: ' + `$_.Exception.Message.Substring(0, 100) -ForegroundColor Red
}

Write-Host ''
Write-Host '[5] Reset to brightness=0...' -ForegroundColor Cyan
try {
    Invoke-WmiMethod -Path 'LENOVO_LIGHTING_METHOD' -Name 'Set_Lighting_Current_Status' `
        -Namespace 'root\\WMI' `
        -ArgumentList 1, 0, 0 `
        -ErrorAction SilentlyContinue | Out-Null
    Write-Host '  Done.' -ForegroundColor Green
} catch {}

Write-Host ''
Write-Host 'Watch your keyboard! Did the brightness change?'
"
pause

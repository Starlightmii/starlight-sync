@echo off
echo ============================================================
echo   Lenovo LOQ - Hardware & Driver Check
echo ============================================================
echo.

echo [1] Checking ACPI keyboard backlight interface...
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '--- ACPI Tables (looking for backlight methods) ---'
Get-ChildItem 'HKLM:\HARDWARE\ACPI' -ErrorAction SilentlyContinue | ForEach-Object { Write-Host $_.Name }

Write-Host ''
Write-Host '--- ACPI DSDT LENOVO entries ---'
Get-ChildItem 'HKLM:\HARDWARE\ACPI\DSDT\LENOVO' -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host $_.Name
    Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue | ForEach-Object {
        $_.PSObject.Properties | Where-Object { $_.Name -notmatch '^PS' } | Select-Object -First 5 | ForEach-Object {
            Write-Host '  ' $_.Name '=' $_.Value
        }
    }
}

Write-Host ''
Write-Host '--- ACPI SSDT LENOVO entries ---'
Get-ChildItem 'HKLM:\HARDWARE\ACPI\SSDT\LENOVO' -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host $_.Name
}
"

echo.
echo [2] Checking keyboard HID devices and drivers...
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '--- Keyboard HID Devices ---'
Get-WmiObject -Class Win32_Keyboard | ForEach-Object {
    Write-Host 'Device: ' $_.Description
    Write-Host 'ID: ' $_.DeviceID
    Write-Host ''
}

Write-Host '--- HID Keyboard Drivers loaded ---'
Get-WmiObject -Class Win32_PnPSignedDriver | Where-Object { `$_.DeviceID -match 'keyboard|kbd|hid' } | Select-Object DeviceName, DriverVersion, Status | Format-Table -AutoSize
"

echo.
echo [3] Checking Lenovo Fn key service...
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '--- LenovoFnAndFunctionKeys service ---'
`$svc = Get-Service -Name 'LenovoFnAndFunctionKeys' -ErrorAction SilentlyContinue
if (`$svc) {
    Write-Host 'Status: ' `$svc.Status
    Write-Host 'StartType: ' `$svc.StartType
} else {
    Write-Host 'Service not found'
}

Write-Host ''
Write-Host '--- Checking for hotkey DLLs ---'
Get-ChildItem 'C:\Windows\System32' -Filter '*hotkey*' -ErrorAction SilentlyContinue | Select-Object Name
Get-ChildItem 'C:\Windows\System32' -Filter '*kbd*' -ErrorAction SilentlyContinue | Select-Object Name
Get-ChildItem 'C:\Windows\System32\DriverStore' -Recurse -Filter '*lenovo*' -ErrorAction SilentlyContinue | Select-Object -First 5 FullName
"

echo.
echo [4] Trying direct ACPI call for backlight...
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '--- Testing ACPI raw methods via WMI ---'
`$acpiTests = @('GBTT', 'GETP', 'SKBL', 'KBLT', 'LIGHTS')
foreach (`$test in `$acpiTests) {
    try {
        `$r = Invoke-WmiMethod -Path 'LENOVO_OTHER_METHOD' -Name `$test -Namespace 'root\wmi' -ErrorAction SilentlyContinue
        if (`$r) { Write-Host 'Found: ' `$test ' = ' `$r }
    } catch { }
}

Write-Host ''
Write-Host '--- LENOVO_OTHER_METHOD class ---'
try {
    `$om = Invoke-WmiMethod -Path 'LENOVO_OTHER_METHOD' -Name 'GetSystemID' -Namespace 'root\wmi' -ErrorAction SilentlyContinue
    Write-Host 'GetSystemID: ' `$om
} catch {
    Write-Host 'LENOVO_OTHER_METHOD error: ' `$_.Exception.Message.Substring(0, 60)
}
"

echo.
echo [5] Checking embedded controller...
echo.
powershell -ExecutionPolicy Bypass -Command "
Write-Host '--- embeddedmodeservice status ---'
`$ec = Get-Service -Name 'embeddedmode' -ErrorAction SilentlyContinue
if (`$ec) {
    Write-Host 'embeddedmode service: ' `$ec.Status
} else {
    Write-Host 'embeddedmode not found'
}

Write-Host ''
Write-Host '--- Checking for EC sysfs on Windows (unusual) ---'
Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Services' | Where-Object { `$_.Name -match 'ec|embed|controller' } | ForEach-Object {
    Write-Host 'Service: ' `$_.Name
    Get-ItemProperty '$($_.PSPath)\Parameters' -ErrorAction SilentlyContinue | ForEach-Object {
        `$_.PSObject.Properties | Where-Object { `$_.Name -notmatch '^PS' } | ForEach-Object {
            Write-Host '  ' `$_.Name '=' `$_.Value
        }
    }
}
"

echo.
echo ============================================================
echo   Done. Check above for any hardware/ACPI info.
echo ============================================================
pause

# Check Vantage Service and try to start it
# Also explore registry for backlight settings

$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Vantage Service + Registry Backlight Check"
Write-Host "============================================================"

# 1. Check Vantage Service
Write-Host "`n[1] VantageService status:" -ForegroundColor Cyan
$vantage = Get-Service -Name "VantageService" -ErrorAction SilentlyContinue
if ($vantage) {
    Write-Host "  Status: $($vantage.Status)"
    Write-Host "  StartType: $($vantage.StartType)"
} else {
    Write-Host "  VantageService not found as a Windows service."
}

# Check ImController service (part of Lenovo Software)
Write-Host "`n[2] ImController service:" -ForegroundColor Cyan
$imcontroller = Get-Service -Name "ImController" -ErrorAction SilentlyContinue
if ($imcontroller) {
    Write-Host "  Status: $($imcontroller.Status)"
    Write-Host "  StartType: $($imcontroller.StartType)"
} else {
    Write-Host "  ImController service not found."
}

# 2. Check registry for backlight settings
Write-Host "`n[3] Registry backlight settings:" -ForegroundColor Cyan
$regPaths = @(
    "HKLM:\SOFTWARE\Lenovo\ShortcutKey",
    "HKLM:\SOFTWARE\Lenovo\HotkeyWidget",
    "HKLM:\SOFTWARE\Lenovo\LenovoFnHotkey",
    "HKLM:\SOFTWARE\Lenovo\VantageService",
    "HKLM:\SYSTEM\CurrentControlSet\Services\ideapad\Parameters"
)
foreach ($path in $regPaths) {
    if (Test-Path $path) {
        Write-Host "  Found: $path"
        Get-ItemProperty -Path $path | ForEach-Object {
            $_.PSObject.Properties | Where-Object { $_.Name -notmatch "PS" } | ForEach-Object {
                Write-Host "    $($_.Name) = $($_.Value)"
            }
        }
    }
}

# 3. Check if there's a backlight control in ACPI via registry
Write-Host "`n[4] ACPI/SMBIOS data:" -ForegroundColor Cyan
$smbios = Get-WmiObject -Class Win32_BIOS -ErrorAction SilentlyContinue
if ($smbios) {
    Write-Host "  Manufacturer: $($smbios.Manufacturer)"
    Write-Host "  Version: $($smbios.SMBIOSBIOSVersion)"
    Write-Host "  Serial: $($smbios.SerialNumber)"
}

# 4. Check what's in the Vantage installation
Write-Host "`n[5] Vantage installation:" -ForegroundColor Cyan
if (Test-Path "C:\ProgramData\Lenovo\Vantage") {
    Write-Host "  C:\ProgramData\Lenovo\Vantage EXISTS"
    Get-ChildItem "C:\ProgramData\Lenovo\Vantage" | ForEach-Object {
        Write-Host "    $($_.Name)"
    }
} else {
    Write-Host "  Vantage folder not found at ProgramData"
}

# 5. Check Lenovo Utility Driver (WMI provider)
Write-Host "`n[6] WMI Provider check:" -ForegroundColor Cyan
try {
    $wp = Get-WmiObject -Class __Win32Provider -Namespace root\wmi | Where-Object { $_.Name -match "Lenovo|Utility" }
    $wp | ForEach-Object {
        Write-Host "  Provider: $($_.Name)"
        Write-Host "    CLSID: $($_.CLSID)"
    }
} catch {}

# 6. Try to get info from LENOVO_UTILITY_DATA (often has system info)
Write-Host "`n[7] LENOVO_UTILITY_DATA:" -ForegroundColor Cyan
try {
    $ud = Invoke-WmiMethod -Path "LENOVO_UTILITY_DATA" -Name "GetUtilityInfo" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($ud) { Write-Host "  GetUtilityInfo: $($ud)" }
} catch {
    Write-Host "  GetUtilityInfo error: $($_.Exception.Message.Substring(0, 60))"
}

# 7. Try direct WMI queries to all LENOVO data classes
Write-Host "`n[8] Querying all LENOVO *_DATA classes:" -ForegroundColor Cyan
$dataClasses = @(
    "LENOVO_UTILITY_DATA",
    "LENOVO_GAMEZONE_DATA",
    "LENOVO_CAPABILITY_DATA_00",
    "LENOVO_CAPABILITY_DATA_01",
    "LENOVO_CAPABILITY_DATA_02",
    "LENOVO_FEATURE_STATUS_DATA"
)
foreach ($cls in $dataClasses) {
    Write-Host -NoNewline "  $cls ... "
    try {
        $result = Get-WmiObject -Query "SELECT * FROM $cls" -Namespace root\wmi -ErrorAction SilentlyContinue
        if ($result) {
            Write-Host "HAS INSTANCES" -ForegroundColor Green
            $result | Select-Object -First 1 | Get-Member -MemberType Property | Select-Object Name
        } else {
            Write-Host "no instance"
        }
    } catch {
        Write-Host "error"
    }
}

Write-Host "`nDone."

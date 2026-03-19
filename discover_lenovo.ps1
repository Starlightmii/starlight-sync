# Complete Discovery for Lenovo LOQ 83GS (MP2PC9YK)
# Run: powershell -ExecutionPolicy Bypass -File discover_lenovo.ps1

$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Complete Lenovo WMI + Driver Discovery"
Write-Host "  Model: Lenovo LOQ 83GS (MP2PC9YK)"
Write-Host "============================================================"

# 1. Check Lenovo Services
Write-Host "`n[1] Lenovo Services:" -ForegroundColor Cyan
$services = Get-Service | Where-Object { $_.Name -match "Lenovo|Vantage|Legion|hotkey|ideapad" }
if ($services) {
    $services | Format-Table Name, DisplayName, Status, StartType -AutoSize
} else {
    Write-Host "  No Lenovo-related services found."
}

# 2. Check Lenovo Processes
Write-Host "`n[2] Lenovo Processes:" -ForegroundColor Cyan
$procs = Get-Process | Where-Object { $_.ProcessName -match "Lenovo|Vantage|Legion|hotkey|ideapad" }
if ($procs) {
    $procs | Format-Table ProcessName, Id -AutoSize
} else {
    Write-Host "  No Lenovo processes running."
}

# 3. Get all LENOVO_* WMI class methods
Write-Host "`n[3] LENOVO WMI Classes in root\wmi:" -ForegroundColor Cyan
$lenovoClasses = Get-WmiObject -Namespace root\wmi -List | Where-Object { $_.Name -match "^LENOVO_" }
$lenovoClasses | Sort-Object Name | ForEach-Object { Write-Host "  $($_.Name)" }

# 4. Try to enumerate ALL methods on LENOVO_LIGHTING_METHOD
Write-Host "`n[4] LENOVO_LIGHTING_METHOD methods:" -ForegroundColor Cyan
$lm = Get-WmiObject -Class LENOVO_LIGHTING_METHOD -Namespace root\wmi
if ($lm) {
    $lm.PSObject.Methods | ForEach-Object { Write-Host "  $($_.Name)" }
} else {
    Write-Host "  No instances found (method provider class)"
    # Try to get the class definition
    $lmClass = Get-WmiObject -Class LENOVO_LIGHTING_METHOD -Namespace root\wmi -List
    if ($lmClass) {
        Write-Host "  Class exists but has no instances."
    }
}

# 5. Try invoking the method with parameters
Write-Host "`n[5] Testing LENOVO_LIGHTING_METHOD calls:" -ForegroundColor Cyan
$testCalls = @(
    @{Method="GetLightingData"},
    @{Method="GetLightingInfo"},
    @{Method="GetLightingState"},
    @{Method="GetKeyboardBacklightState"},
    @{Method="GetBacklightState"}
)
foreach ($call in $testCalls) {
    Write-Host -NoNewline "  $('{0}' -f $($call.Method)) ... "
    try {
        $result = Invoke-WmiMethod -Path "LENOVO_LIGHTING_METHOD" -Name $call.Method -Namespace root\wmi -ErrorAction Stop
        Write-Host "Result: $($result)" -ForegroundColor Green
    } catch {
        Write-Host "error: $($_.Exception.Message.Substring(0, [Math]::Min(50, $_.Exception.Message.Length)))"
    }
}

# 6. Try LENOVO_LIGHTING_DATA
Write-Host "`n[6] Testing LENOVO_LIGHTING_DATA:" -ForegroundColor Cyan
try {
    $ld = Invoke-WmiMethod -Path "LENOVO_LIGHTING_DATA" -Name "GetLightingData" -Namespace root\wmi -ErrorAction Stop
    Write-Host "  GetLightingData: $ld"
} catch {
    Write-Host "  GetLightingData error (expected): $($_.Exception.Message.Substring(0, 80))"
}

# 7. Check ideapad_laptop driver (Windows kernel driver for consumer Lenovo)
Write-Host "`n[7] Checking ideapad_laptop driver status:" -ForegroundColor Cyan
$driver = Get-WmiObject -Class Win32_SystemDriver | Where-Object { $_.Name -match "ideapad" }
if ($driver) {
    $driver | Format-Table Name, DisplayName, State, StartMode -AutoSize
} else {
    Write-Host "  ideapad_laptop driver not loaded (this is normal for LOQ)"
}

# 8. Try Fn+Space key simulation approach
Write-Host "`n[8] Checking ACPI for keyboard backlight:" -ForegroundColor Cyan
$acpi = Get-WmiObject -Namespace root\wmi -Class *ACPI* -ErrorAction SilentlyContinue
if ($acpi) {
    Write-Host "  ACPI classes found:"
    $acpi | ForEach-Object { Write-Host "    $($_.Name)" }
} else {
    Write-Host "  No ACPI classes found."
}

# 9. Check device drivers for keyboard backlight
Write-Host "`n[9] Device manager - keyboards:" -ForegroundColor Cyan
$kbs = Get-WmiObject -Class Win32_Keyboard -ErrorAction SilentlyContinue
if ($kbs) {
    $kbs | ForEach-Object {
        Write-Host "  Device: $($_.Description)"
        Write-Host "  DeviceID: $($_.DeviceID)"
    }
}

Write-Host "`nDone."

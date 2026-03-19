# WMI Deep Discovery for Lenovo LOQ 83GS
# Run in PowerShell as Admin: powershell -ExecutionPolicy Bypass -File discover_wmi.ps1

Write-Host "=" * 60
Write-Host "  WMI Deep Discovery - Lenovo LOQ 83GS (MP2PC9YK)"
Write-Host "=" * 60

$namespaces = @("root\wmi", "root\WMI", "root")

foreach ($ns in $namespaces) {
    Write-Host "`nScanning namespace: $ns"
    try {
        $classes = Get-WmiObject -Namespace $ns -List -ErrorAction SilentlyContinue | Where-Object {
            $_.Name -match "keyboard|backlight|light|led|kbd|legion|loq|ideapad|consumer|sysman"
        }
        if ($classes) {
            $classes | ForEach-Object { Write-Host "  FOUND: $($_.Name)" -ForegroundColor Green }
        } else {
            Write-Host "  No matching classes."
        }
    } catch {
        Write-Host "  Error: $_"
    }
}

Write-Host "`n" + "=" * 60
Write-Host "  ALL classes in root\wmi (filtered by name)"
Write-Host "=" * 60

try {
    $all = Get-WmiObject -Namespace root\wmi -List -ErrorAction SilentlyContinue
    $all | Where-Object { $_.Name -match ".*" } | Select-Object -First 50 Name | Format-Table
} catch {
    Write-Host "Error: $_"
}

Write-Host "`n" + "=" * 60
Write-Host "  Searching for keyboard/LED-related WMI instances (running objects)"
Write-Host "=" * 60

# Get instances
$queries = @(
    "SELECT * FROM LENOVO_KeyboardBacklightTable",
    "SELECT * FROM LENOVO_KSLCKeyboardBacklightTable", 
    "SELECT * FROM KeyboardBacklightAccessBehavior",
    "SELECT * FROM LenovoKeyboardBacklight",
    "SELECT * FROM IdeapadKeyboardBacklight",
    "SELECT * FROM LENOVO_HardwareEvent",
    "SELECT * FROM LENOVO_SystemManagement",
    "SELECT * FROM Lenovo_WmiBusEvent",
    "SELECT * FROM Win32_Keyboard",
    "SELECT * FROM Win32_DesktopMonitor"
)

foreach ($q in $queries) {
    $cls = ($q -replace "SELECT \* FROM ", "").Trim()
    Write-Host -NoNewline "  Testing $cls ... "
    try {
        $r = Get-WmiObject -Query $q -Namespace root\wmi -ErrorAction SilentlyContinue
        if ($r) {
            Write-Host "FOUND!" -ForegroundColor Green
            $r | Get-Member -MemberType Property | Select-Object Name | Format-Table
        } else {
            Write-Host "not found"
        }
    } catch {
        Write-Host "error: $($_.Exception.Message.Substring(0, [Math]::Min(50, $_.Exception.Message.Length)))"
    }
}

Write-Host "`nDone."

# Lenovo LOQ Keyboard Breathing Effect - Pure PowerShell
# Run as Administrator in PowerShell
# Or run via: Start-Process powershell -Verb RunAs -ArgumentList "-ExecutionPolicy Bypass -File `"$PSScriptRoot\keyboard_breathing.ps1`""

param(
    [int]$CycleUp = 3,      # seconds inhale
    [int]$CycleDown = 3,    # seconds exhale
    [int]$MinLevel = 0,     # minimum brightness 0-100
    [int]$MaxLevel = 100,   # maximum brightness 0-100
    [switch]$Test           # just test, don't loop
)

$ErrorActionPreference = "Stop"

$WMI_NAMESPACE = "root\wmi"
$CLASS_NAME = "LENOVO_LIGHTING_METHOD"
$METHOD_GET = "Get_Lighting_Current_Status"
$METHOD_SET = "Set_Lighting_Current_Status"

Write-Host "================================================================"
Write-Host "  Lenovo LOQ Keyboard Breathing Effect - PowerShell"
Write-Host "================================================================"
Write-Host ""

# Admin check
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[X] Administrator privileges required!" -ForegroundColor Red
    Write-Host "    Run PowerShell as Administrator, then run this script."
    exit 1
}

# Get WMI service
Write-Host "[*] Connecting to WMI..."
try {
    $service = Get-WmiObject -Namespace $WMI_NAMESPACE -List -ErrorAction Stop | Where-Object { $_.Name -eq $CLASS_NAME }
    if (-not $service) {
        Write-Host "[X] WMI class not found: $CLASS_NAME" -ForegroundColor Red
        exit 1
    }
    Write-Host "  [OK] Class: $CLASS_NAME" -ForegroundColor Green
} catch {
    Write-Host "[X] WMI error: $_" -ForegroundColor Red
    exit 1
}

# Try to get current brightness (read-only test)
Write-Host "[*] Reading current brightness..."
try {
    $status = Invoke-WmiMethod -Path $CLASS_NAME -Name $METHOD_GET -Namespace $WMI_NAMESPACE -ErrorAction Stop
    Write-Host "  Current brightness: $status" -ForegroundColor Cyan
} catch {
    Write-Host "  [--] Could not read brightness (normal if no instance): $($_.Exception.Message.Substring(0, 80))" -ForegroundColor Yellow
}

# Test setting brightness
Write-Host "[*] Testing brightness control..."
$testLevels = @(0, 50, 100, 0)  # cycle through
foreach ($level in $testLevels) {
    Write-Host -NoNewline "  Setting brightness=$level ... "
    try {
        Invoke-WmiMethod -Path $CLASS_NAME -Name $METHOD_SET -Namespace $WMI_NAMESPACE -ArgumentList $level -ErrorAction Stop | Out-Null
        Write-Host "OK" -ForegroundColor Green
        Start-Sleep -Milliseconds 300
    } catch {
        Write-Host "FAILED" -ForegroundColor Red
        Write-Host "  Error: $($_.Exception.Message.Substring(0, [Math]::Min(100, $_.Exception.Message.Length)))" -ForegroundColor Yellow
        
        # Check if it's an "Invalid parameter" or "Not implemented" error
        $errMsg = $_.Exception.Message
        if ($errMsg -match "not implement") {
            Write-Host "`n[X] Method returns 'Not Implemented'" -ForegroundColor Red
            Write-Host "    This means the Vantage WMI provider doesn't fully support" -ForegroundColor Red
            Write-Host "    backlight control on your model. Try Arch Linux instead." -ForegroundColor Red
        } elseif ($errMsg -match "Invalid method") {
            Write-Host "`n[X] Method signature mismatch" -ForegroundColor Red
            Write-Host "    The method exists but requires different parameters." -ForegroundColor Red
        }
        exit 1
    }
}

Write-Host ""
Write-Host "[OK] Brightness control is working!" -ForegroundColor Green

if ($Test) {
    Write-Host "`n[Test mode] Exiting after successful test." -ForegroundColor Cyan
    exit 0
}

# Breathing loop
Write-Host "[*] Starting breathing effect..." -ForegroundColor Cyan
Write-Host "    Press Ctrl+C to stop." -ForegroundColor Cyan
Write-Host ""

$steps = 60
try {
    while ($true) {
        # Inhale: Min -> Max
        for ($i = 0; $i -le $steps; $i++) {
            $progress = $i / $steps
            $brightness = [int]($MinLevel + ($MaxLevel - $MinLevel) * [Math]::Sin(($progress * [Math]::PI / 2)))
            try {
                Invoke-WmiMethod -Path $CLASS_NAME -Name $METHOD_SET -Namespace $WMI_NAMESPACE -ArgumentList $brightness -ErrorAction SilentlyContinue | Out-Null
            } catch { }
            Start-Sleep -Milliseconds ([int](($CycleUp * 1000) / $steps))
        }

        Start-Sleep -Milliseconds 100

        # Exhale: Max -> Min
        for ($i = 0; $i -le $steps; $i++) {
            $progress = $i / $steps
            $brightness = [int]($MinLevel + ($MaxLevel - $MinLevel) * [Math]::Cos(($progress * [Math]::PI / 2)))
            try {
                Invoke-WmiMethod -Path $CLASS_NAME -Name $METHOD_SET -Namespace $WMI_NAMESPACE -ArgumentList $brightness -ErrorAction SilentlyContinue | Out-Null
            } catch { }
            Start-Sleep -Milliseconds ([int](($CycleDown * 1000) / $steps))
        }

        Start-Sleep -Milliseconds 150
    }
} catch {
    # Ctrl+C
}

# Restore minimum on exit
Write-Host ""
Write-Host "[*] Restoring minimum brightness..." -ForegroundColor Cyan
try {
    Invoke-WmiMethod -Path $CLASS_NAME -Name $METHOD_SET -Namespace $WMI_NAMESPACE -ArgumentList $MinLevel -ErrorAction SilentlyContinue | Out-Null
} catch { }
Write-Host "Done." -ForegroundColor Green

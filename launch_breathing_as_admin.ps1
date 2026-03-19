# Launch keyboard_breathing_windows.py with admin rights
# Run: powershell -ExecutionPolicy Bypass -File launch_breathing_as_admin.ps1

$ErrorActionPreference = "SilentlyContinue"

$scriptPath = "C:\Users\panka\Documents\keyboard_breathing\keyboard_breathing_windows.py"
$pythonExe = "C:\Users\panka\Documents\.venv\Scripts\python.exe"

Write-Host "============================================================"
Write-Host "  Launching Breathing Script with Admin Rights"
Write-Host "============================================================"

if (-not (Test-Path $scriptPath)) {
    Write-Host "[X] Script not found: $scriptPath"
    exit 1
}

if (-not (Test-Path $pythonExe)) {
    Write-Host "[X] Python not found: $pythonExe"
    exit 1
}

Write-Host "[*] Script: $scriptPath"
Write-Host "[*] Python: $pythonExe"
Write-Host ""

# Try to start with elevation
try {
    Write-Host "[*] Requesting admin elevation..."
    $proc = Start-Process -FilePath $pythonExe -ArgumentList $scriptPath -Verb RunAs -PassThru -Wait
    Write-Host "[*] Process exited with code: $($proc.ExitCode)"
} catch {
    Write-Host "[X] Failed to start elevated: $_"
    Write-Host ""
    Write-Host "Manually run in Admin PowerShell:"
    Write-Host "  cd C:\Users\panka\Documents\keyboard_breathing"
    Write-Host "  ..\.venv\Scripts\python.exe keyboard_breathing_windows.py"
}

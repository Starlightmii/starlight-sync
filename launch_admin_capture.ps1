# Launch keyboard_breathing_windows.py with admin rights, capture output
$ErrorActionPreference = "SilentlyContinue"

$scriptPath = "C:\Users\panka\Documents\keyboard_breathing\keyboard_breathing_windows.py"
$pythonExe = "C:\Users\panka\Documents\.venv\Scripts\python.exe"
$logPath = "C:\Users\panka\Documents\keyboard_breathing\breathing_test.log"

Write-Host "============================================================"
Write-Host "  Admin Breathing Test (output to log)"
Write-Host "============================================================"

# Remove old log
Remove-Item $logPath -ErrorAction SilentlyContinue

# Build command that redirects output
$cmd = "cmd /c `"$pythonExe `"$scriptPath`" > `"$logPath`" 2>&1`""

Write-Host "[*] Starting elevated process..."
Write-Host "[*] Output will go to: $logPath"
Write-Host ""

try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = "cmd.exe"
    $psi.Arguments = "/c `"$pythonExe `"$scriptPath`" > `"$logPath`" 2>&1`""
    $psi.Verb = "RunAs"
    $psi.UseShellExecute = $true
    $proc = [System.Diagnostics.Process]::Start($psi)
    $proc.WaitForExit()
    Write-Host "[*] Process exited with code: $($proc.ExitCode)"
} catch {
    Write-Host "[X] Failed to start elevated: $_"
}

# Wait a moment for file to flush
Start-Sleep -Seconds 2

# Read and display log
Write-Host ""
Write-Host "============================================================"
Write-Host "  Script Output:"
Write-Host "============================================================"
if (Test-Path $logPath) {
    Get-Content $logPath
} else {
    Write-Host "[X] No log file created"
}

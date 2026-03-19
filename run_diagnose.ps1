$ErrorActionPreference = "SilentlyContinue"
$scriptPath = "C:\Users\panka\Documents\keyboard_breathing\diagnose_wmi.py"
$pythonExe = "C:\Users\panka\Documents\.venv\Scripts\python.exe"
$logPath = "C:\Users\panka\Documents\keyboard_breathing\diagnose_wmi.log"
Remove-Item $logPath -ErrorAction SilentlyContinue

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = "cmd.exe"
$psi.Arguments = "/c `"$pythonExe `"$scriptPath`" > `"$logPath`" 2>&1`""
$psi.Verb = "RunAs"
$psi.UseShellExecute = $true
$proc = [System.Diagnostics.Process]::Start($psi)
$proc.WaitForExit()

Start-Sleep -Seconds 2

if (Test-Path $logPath) {
    Get-Content $logPath
}

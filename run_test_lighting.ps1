$ErrorActionPreference = "SilentlyContinue"
$logPath = "C:\Users\panka\Documents\keyboard_breathing\test_lenovo_lighting.log"
Remove-Item $logPath -ErrorAction SilentlyContinue
$scriptPath = "C:\Users\panka\Documents\keyboard_breathing\test_lenovo_lighting.ps1"
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = "cmd.exe"
$psi.Arguments = "/c powershell -ExecutionPolicy Bypass -File `"$scriptPath`" > `"$logPath`" 2>&1"
$psi.Verb = "RunAs"
$psi.UseShellExecute = $true
$proc = [System.Diagnostics.Process]::Start($psi)
$proc.WaitForExit()
Start-Sleep -Seconds 2
if (Test-Path $logPath) { Get-Content $logPath }

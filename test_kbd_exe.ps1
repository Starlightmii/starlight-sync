# Test IdeaKBDManager executables for command-line help

$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Testing IdeaKBDManager executables"
Write-Host "============================================================"

$exe1 = "C:\ProgramData\Lenovo\Vantage\Addins\IdeaKBDManagerAddin\1.0.3.77\WriteRegConsoleApp.exe"
$exe2 = "C:\ProgramData\Lenovo\Vantage\Addins\IdeaKBDManagerAddin\1.0.3.77\HotkeyWidget.exe"

Write-Host "`n[1] WriteRegConsoleApp.exe:"
Write-Host "  Testing with /help flag..."
$proc = Start-Process -FilePath $exe1 -ArgumentList "/help" -PassThru -NoNewWindow -Wait -ErrorAction SilentlyContinue
Write-Host "  Exit code: $($proc.ExitCode)"

Write-Host "`n  Testing raw execution (no args)..."
$proc2 = Start-Process -FilePath $exe1 -PassThru -NoNewWindow -Wait -ErrorAction SilentlyContinue
Write-Host "  Exit code: $($proc2.ExitCode)"

Write-Host "`n[2] HotkeyWidget.exe:"
Write-Host "  Testing with /? flag..."
$proc3 = Start-Process -FilePath $exe2 -ArgumentList "/?" -PassThru -NoNewWindow -Wait -ErrorAction SilentlyContinue
Write-Host "  Exit code: $($proc3.ExitCode)"

Write-Host "`n[3] Listing all files in IdeaKBDManagerAddin:"
Get-ChildItem "C:\ProgramData\Lenovo\Vantage\Addins\IdeaKBDManagerAddin\1.0.3.77" -Recurse | Format-Table Name, Length -AutoSize

Write-Host "`n[4] Checking Lenovo.Vantage.(IdeaKBDManagerAddin).exe:"
$addin = "C:\Program Files (x86)\Lenovo\VantageService\4.2601.21.0\LenovoVantage-(IdeaKBDManagerAddin).exe"
if (Test-Path $addin) {
    Write-Host "  File exists: $addin"
    $fi = Get-Item $addin
    Write-Host "  Size: $($fi.Length) bytes"
} else {
    Write-Host "  Not found"
}

Write-Host "`nDone."

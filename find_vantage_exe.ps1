# Find Vantage executables and check for keyboard backlight control
$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Vantage Executable Finder"
Write-Host "============================================================"

# Find all exe files in Vantage directory
Write-Host "`n[1] Vantage executables:"
Get-ChildItem "C:\ProgramData\Lenovo\Vantage" -Recurse -File |
    Where-Object { $_.Extension -eq ".exe" } |
    Select-Object -First 20 FullName

# Find executables in Program Files
Write-Host "`n[2] Lenovo executables in Program Files:"
Get-ChildItem "C:\Program Files\Lenovo" -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Extension -eq ".exe" } |
    Select-Object -First 20 FullName

# Find executables in Program Files (x86)
Write-Host "`n[3] Lenovo executables in Program Files (x86):"
Get-ChildItem "C:\Program Files (x86)\Lenovo" -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Extension -eq ".exe" } |
    Select-Object -First 20 FullName

# Check startup entries for Lenovo
Write-Host "`n[4] Lenovo startup entries:"
Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" |
    Get-Member -MemberType NoteProperty |
    Where-Object { $_.Name -match "Lenovo|Vantage|Legion" } |
    ForEach-Object {
        $val = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run").$($_.Name)
        Write-Host "  $($_.Name) = $val"
    }

# Check if there's a specific utility for keyboard
Write-Host "`n[5] IdeaKBDManagerAddin (keyboard manager):"
$kbdPath = "C:\ProgramData\Lenovo\Vantage\Addins\IdeaKBDManagerAddin\1.0.3.77"
if (Test-Path $kbdPath) {
    Get-ChildItem $kbdPath -Recurse -File |
        Where-Object { $_.Extension -eq ".exe" } |
        Select-Object FullName
} else {
    Write-Host "  Not found at expected path"
}

Write-Host "`nDone."

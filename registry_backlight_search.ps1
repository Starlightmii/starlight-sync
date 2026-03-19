# Deep registry search for keyboard backlight settings
$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Deep Registry Backlight Search"
Write-Host "============================================================"

# Search registry for backlight-related values
$searchRoots = @(
    "HKLM:\SYSTEM\CurrentControlSet\Services",
    "HKLM:\SYSTEM\CurrentControlSet\Enum",
    "HKLM:\SOFTWARE",
    "HKCU:\SOFTWARE",
    "HKLM:\HARDWARE\ACPI"
)

$keywords = @("backlight", "kbdlight", "keyboardlight", "ledbright", "brightness", "kblight", "kb_light")

foreach ($root in $searchRoots) {
    Write-Host "`nSearching: $root" -ForegroundColor Cyan
    $found = $false
    
    Get-ChildItem -Path $root -Recurse -ErrorAction SilentlyContinue |
        ForEach-Object {
            $props = $_ | Get-ItemProperty -ErrorAction SilentlyContinue
            if ($props) {
                $props.PSObject.Properties | ForEach-Object {
                    foreach ($kw in $keywords) {
                        if ($_.Name -match $kw) {
                            if (-not $found) { Write-Host "  Keys with '$kw':"; $found = $true }
                            Write-Host "    $($_.PSPath) -> $($_.Name) = $($_.Value)"
                            break
                        }
                    }
                }
            }
        }
    
    if (-not $found) { Write-Host "  No backlight-related entries found." }
}

# Also check ACPI DSDT table via registry
Write-Host "`n" + "=" * 60
Write-Host "  ACPI/DSDT via registry" -ForegroundColor Cyan
Write-Host "=" * 60

Get-ChildItem "HKLM:\HARDWARE\ACPI" -Recurse -ErrorAction SilentlyContinue |
    ForEach-Object {
        $props = $_ | Get-ItemProperty -ErrorAction SilentlyContinue
        if ($props) {
            $props.PSObject.Properties | Where-Object {
                $_.Name -match "backlight|light|brightness|keyboard"
            } | ForEach-Object {
                Write-Host "  $($_.PSPath) -> $($_.Name) = $($_.Value)"
            }
        }
    }

# Check the ACPI table mapping
Write-Host "`n" + "=" * 60
Write-Host "  ACPI DSDT Table" -ForegroundColor Cyan
Write-Host "=" * 60
Get-ChildItem "HKLM:\HARDWARE\ACPI\DSDT" -Recurse -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "  $($_.Name)"
        Get-ItemProperty -Path $_.PSPath -ErrorAction SilentlyContinue |
            Get-Member -MemberType NoteProperty |
            Select-Object -First 10 Name |
            ForEach-Object { Write-Host "    $($_.Name)" }
    }

# Check SystemCurrentControlSet services for anything resembling keyboard/EC control
Write-Host "`n" + "=" * 60
Write-Host "  Services related to keyboard/hotkey/EC" -ForegroundColor Cyan
Write-Host "=" * 60
Get-ChildItem "HKLM:\SYSTEM\CurrentControlSet\Services" -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match "kbd|keyboard|hotkey|ideapad|lenovo|ec|embedded" } |
    ForEach-Object {
        Write-Host "  $($_.Name)"
    }

Write-Host "`nDone."

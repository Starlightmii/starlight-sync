# Targeted registry check for backlight control
$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Targeted Registry Backlight Paths"
Write-Host "============================================================"

# Check IDEAPAD/SystemBoard services (if any)
Write-Host "`n[1] Services related to keyboard/EC:"
Get-ChildItem "HKLM:\SYSTEM\CurrentControlSet\Services" |
    Where-Object { $_.Name -match "kbd|keyboard|hotkey|ideapad|ec|embedded|lenovo|surface" } |
    ForEach-Object {
        Write-Host "  $($_.Name)"
        $params = Get-ItemProperty "$($_.PSPath)\Parameters" -ErrorAction SilentlyContinue
        if ($params) {
            $params.PSObject.Properties | Where-Object { $_.Name -notmatch "^PS" } | ForEach-Object {
                Write-Host "    $($_.Name) = $($_.Value)"
            }
        }
    }

# Check ACPI DSDT for keyboard backlight method names
Write-Host "`n[2] ACPI DSDT table entries:"
Get-ChildItem "HKLM:\HARDWARE\ACPI\DSDT" -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "  DSDT: $($_.Name)"
        Write-Host "  Values:"
        Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue |
            Get-Member -MemberType NoteProperty |
            Where-Object { $_.Name -notmatch "^PS" } |
            Select-Object -First 10 Name |
            ForEach-Object { Write-Host "    $($_.Name)" }
    }

# Check for keyboard backlight class in a specific ACPI path
Write-Host "`n[3] ACPI tables:"
Get-ChildItem "HKLM:\HARDWARE\ACPI" -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "  $($_.Name)"
    }

# Check SSDT tables
Write-Host "`n[4] ACPI SSDT tables:"
Get-ChildItem "HKLM:\HARDWARE\ACPI\SSDT" -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "  SSDT: $($_.Name)"
    }

# Check for HAL (Hardware Abstraction Layer) updates
Write-Host "`n[5] Checking HKLM\SOFTWARE for Lenovo keyboard registry keys:"
Get-ChildItem "HKLM:\SOFTWARE\Lenovo" -Recurse -Depth 2 -ErrorAction SilentlyContinue |
    ForEach-Object {
        $props = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
        if ($props) {
            $hasLight = $props.PSObject.Properties | Where-Object {
                $_.Name -match "backlight|light|brightness|kbd|keyboard"
            }
            if ($hasLight) {
                Write-Host "  Key: $($_.Name)"
                $hasLight | ForEach-Object {
                    Write-Host "    $($_.Name) = $($_.Value)"
                }
            }
        }
    }

# Check if Fn+Space is registered as a hotkey
Write-Host "`n[6] HotkeyWidget shortcut key settings:"
Get-ItemProperty "HKLM:\SOFTWARE\Lenovo\ShortcutKey" -ErrorAction SilentlyContinue |
    Get-Member -MemberType NoteProperty |
    Where-Object { $_.Name -notmatch "^PS" } |
    ForEach-Object {
        $val = (Get-ItemProperty "HKLM:\SOFTWARE\Lenovo\ShortcutKey").$($_.Name)
        Write-Host "  $($_.Name) = $val"
    }

Write-Host "`nDone."

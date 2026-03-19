# Query LENOVO WMI providers and method signatures
# Run: powershell -ExecutionPolicy Bypass -File query_lenovo_methods.ps1

Write-Host "=" * 60
Write-Host "  Deep Lenovo WMI Analysis"
Write-Host "=" * 60

# 1. Get LENOVO_GAMEZONE_DATA (likely holds current settings)
Write-Host "`n=== LENOVO_GAMEZONE_DATA ===" -ForegroundColor Cyan
try {
    $gz = Get-WmiObject -Query "SELECT * FROM LENOVO_GAMEZONE_DATA" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($gz) {
        $gz | ForEach-Object {
            Write-Host "Instance found - Properties:"
            $_.PSObject.Properties | ForEach-Object {
                Write-Host "  $($_.Name) = $($_.Value)"
            }
        }
    } else {
        Write-Host "No instance. Trying method invocation..."
    }
} catch {
    Write-Host "Error: $_"
}

# 2. Get LENOVO_LIGHTING_DATA properties
Write-Host "`n=== LENOVO_LIGHTING_DATA ===" -ForegroundColor Cyan
try {
    $ld = Get-WmiObject -Query "SELECT * FROM LENOVO_LIGHTING_DATA" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($ld) {
        $ld | ForEach-Object {
            Write-Host "Instance found - Properties:"
            $_.PSObject.Properties | ForEach-Object {
                Write-Host "  $($_.Name) = $($_.Value)"
            }
        }
    } else {
        Write-Host "No static instance. This class may require method calls."
    }
} catch {
    Write-Host "Error: $_"
}

# 3. Try to invoke LENOVO_LIGHTING_METHOD - enumerate its methods
Write-Host "`n=== LENOVO_LIGHTING_METHOD - Invoking ===" -ForegroundColor Cyan
try {
    $lm = Get-WmiObject -Query "SELECT * FROM LENOVO_LIGHTING_METHOD" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($lm) {
        Write-Host "Found! Invoking GetMembers..."
        $lm.PSObject.Methods | ForEach-Object { Write-Host "  Method: $($_.Name)" }
    } else {
        Write-Host "No instance (expected - it's a method provider class)"
    }
} catch {
    Write-Host "Error: $_"
}

# 4. Check the WMI provider that implements these
Write-Host "`n=== WMI Provider Info ===" -ForegroundColor Cyan
try {
    $providers = Get-WmiObject -Namespace root\wmi -Query "SELECT * FROM __Win32Provider" -ErrorAction SilentlyContinue
    $providers | Where-Object { $_.Name -match "LENOVO|LEGION|lighting" } | ForEach-Object {
        Write-Host "Provider: $($_.Name)"
        Write-Host "  CLSID: $($_.CLSID)"
    }
} catch {
    Write-Host "Error: $_"
}

# 5. Check __Provider class info
Write-Host "`n=== Checking for Lighting provider registration ===" -ForegroundColor Cyan
try {
    $reg = Get-WmiObject -Namespace root\wmi -Query "SELECT * FROM __ClassProviderRegistration" -ErrorAction SilentlyContinue
    $reg | Where-Object { $_.Provider -match "LENOVO|lighting" } | ForEach-Object {
        Write-Host "Registered: $($_.Provider)"
    }
} catch {}

# 6. Check which process owns the Lenovo WMI provider
Write-Host "`n=== Lenovo WMI Provider Process ===" -ForegroundColor Cyan
try {
    $objs = Get-WmiObject -Namespace root\wmi -Query "SELECT * FROM LENOVO_LIGHTING_EVENT" -ErrorAction SilentlyContinue 2>$null
    if ($objs) {
        Write-Host "LENOVO_LIGHTING_EVENT has instances"
    }
} catch {}

# 7. Try directly calling known lighting methods via WMI
Write-Host "`n=== Attempting direct method calls ===" -ForegroundColor Cyan

$methodCalls = @(
    @{Class="LENOVO_LIGHTING_METHOD"; Method="GetLightingData"},
    @{Class="LENOVO_LIGHTING_METHOD"; Method="SetLighting"},
    @{Class="LENOVO_LIGHTING_METHOD"; Method="GetLightingState"},
    @{Class="LENOVO_LIGHTING_METHOD"; Method="SetKeyboardBacklight"},
    @{Class="LENOVO_GAMEZONE_DATA"; Method="GetLightingState"},
    @{Class="LENOVO_GAMEZONE_DATA"; Method="SetKeyboardBacklightBrightness"}
)

foreach ($call in $methodCalls) {
    Write-Host -NoNewline "  Calling $($call.Class)::$($call.Method) ... "
    try {
        $result = Invoke-WmiMethod -Path $call.Class -Name $call.Method -Namespace root\wmi -ErrorAction SilentlyContinue
        if ($result) {
            Write-Host "Result: $result" -ForegroundColor Green
        } else {
            Write-Host "returned null/empty"
        }
    } catch {
        Write-Host "error: $($_.Exception.Message.Substring(0, [Math]::Min(60, $_.Exception.Message.Length)))"
    }
}

# 8. Try BTKBD (Backlit Keyboard?) events
Write-Host "`n=== LENOVO_BTKBD_EVENT ===" -ForegroundColor Cyan
try {
    $btkbd = Get-WmiObject -Query "SELECT * FROM LENOVO_BTKBD_EVENT" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($btkbd) {
        $btkbd | ForEach-Object {
            Write-Host "Instance:"
            $_.PSObject.Properties | ForEach-Object { Write-Host "  $($_.Name) = $($_.Value)" }
        }
    } else {
        Write-Host "No running instances (event class, fires on changes)"
    }
} catch {
    Write-Host "Error: $_"
}

Write-Host "`nDone."

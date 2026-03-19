# Test LENOVO_LIGHTING_METHOD with PowerShell WMI cmdlets
# This handles parameter conversion properly

$ErrorActionPreference = "SilentlyContinue"

Write-Host "============================================================"
Write-Host "  Testing LENOVO_LIGHTING_METHOD via PowerShell"
Write-Host "============================================================"

# Test 1: Try Get_Lighting_Current_Status (getter, usually simpler)
Write-Host "`n[1] Get_Lighting_Current_Status:"
try {
    $result = Invoke-WmiMethod -Path "LENOVO_LIGHTING_METHOD" -Name "Get_Lighting_Current_Status" -Namespace root\wmi -ErrorAction Stop
    Write-Host "  Result: $result" -ForegroundColor Green
    Write-Host "  Result type: $($result.GetType().FullName)"
} catch {
    Write-Host "  Error: $($_.Exception.Message.Substring(0, [Math]::Min(100, $_.Exception.Message.Length)))"
}

# Test 2: Try Set_Lighting_Current_Status with various param names
Write-Host "`n[2] Set_Lighting_Current_Status (int params):"
$intTests = @(0, 1, 50, 100)
foreach ($val in $intTests) {
    Write-Host -NoNewline "  Testing value=$val ... "
    try {
        $result = Invoke-WmiMethod -Path "LENOVO_LIGHTING_METHOD" -Name "Set_Lighting_Current_Status" -Namespace root\wmi -ArgumentList $val -ErrorAction Stop
        Write-Host "OK: $result" -ForegroundColor Green
    } catch {
        Write-Host "Error: $($_.Exception.Message.Substring(0, [Math]::Min(80, $_.Exception.Message.Length)))"
    }
}

# Test 3: Try as [int] cast
Write-Host "`n[3] Set_Lighting_Current_Status with [int] casts:"
foreach ($val in @(0, 100)) {
    Write-Host -NoNewline "  Testing [int]$val ... "
    try {
        $result = Invoke-WmiMethod -Path "LENOVO_LIGHTING_METHOD" -Name "Set_Lighting_Current_Status" -Namespace root\wmi -ArgumentList ([int]$val) -ErrorAction Stop
        Write-Host "OK: $result" -ForegroundColor Green
    } catch {
        Write-Host "Error: $($_.Exception.Message.Substring(0, [Math]::Min(80, $_.Exception.Message.Length)))"
    }
}

# Test 4: Check what parameters the method expects
Write-Host "`n[4] Method parameter details:"
try {
    $class = Get-WmiClass -Namespace root\wmi -Class LENOVO_LIGHTING_METHOD -ErrorAction Stop
    $method = $class.Methods | Where-Object { $_.Name -eq "Set_Lighting_Current_Status" }
    if ($method) {
        Write-Host "  Name: $($method.Name)"
        Write-Host "  InParameters: $($method.InParameters)"
        Write-Host "  OutParameters: $($method.OutParameters)"
        Write-Host "  Qualifiers: $($method.Qualifiers | ForEach-Object { $_.Name })"
    }
} catch {
    Write-Host "  Error getting method details: $_"
}

# Test 5: Try getting instances first then calling method on them
Write-Host "`n[5] Get instances then call method:"
try {
    $instances = Get-WmiObject -Namespace root\wmi -Query "SELECT * FROM LENOVO_LIGHTING_METHOD" -ErrorAction Stop
    Write-Host "  Found $($instances.Count) instance(s)"
    foreach ($inst in $instances) {
        Write-Host "  Instance: $inst"
        Write-Host "  Properties: $($inst.PSBase.Properties | Select-Object -ExpandProperty Name)"
        Write-Host -NoNewline "  Calling Get_Lighting_Current_Status ... "
        try {
            $r = $inst.Get_Lighting_Current_Status()
            Write-Host "Result: $r" -ForegroundColor Green
        } catch {
            Write-Host "Error: $($_.Exception.Message.Substring(0, 80))"
        }
        Write-Host -NoNewline "  Calling Set_Lighting_Current_Status(50) ... "
        try {
            $inst.Set_Lighting_Current_Status(50)
            Write-Host "OK" -ForegroundColor Green
        } catch {
            Write-Host "Error: $($_.Exception.Message.Substring(0, 80))"
        }
    }
} catch {
    Write-Host "  Error: $_"
}

# Test 6: Try with byte array (some Lenovo methods use this)
Write-Host "`n[6] Set_Lighting_Current_Status with byte array:"
$byteTests = @(
    ,[byte[]](50),
    ,[byte[]](0, 50),
    ,[byte[]](0, 0, 50)
)
foreach ($bytes in $byteTests) {
    Write-Host -NoNewline "  Testing byte[] length=$($bytes.Length) ... "
    try {
        $result = Invoke-WmiMethod -Path "LENOVO_LIGHTING_METHOD" -Name "Set_Lighting_Current_Status" -Namespace root\wmi -ArgumentList $bytes -ErrorAction Stop
        Write-Host "OK: $result" -ForegroundColor Green
    } catch {
        Write-Host "Error: $($_.Exception.Message.Substring(0, 60))"
    }
}

Write-Host "`nDone."

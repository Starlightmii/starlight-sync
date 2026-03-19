# Query the found Lenovo Lighting WMI classes
# Run: powershell -ExecutionPolicy Bypass -File query_lighting.ps1

Write-Host "=" * 60
Write-Host "  Querying LENOVO_LIGHTING_* Classes"
Write-Host "=" * 60

$lightingClasses = @(
    "LENOVO_LIGHTING_DATA",
    "LENOVO_LIGHTING_METHOD",
    "LENOVO_LIGHTING_EVENT",
    "LENOVO_BTKBD_EVENT",
    "LENOVO_GAMEZONE_LIGHT_PROFILE_CHANGE_EVENT"
)

foreach ($cls in $lightingClasses) {
    Write-Host "`n=== $cls ===" -ForegroundColor Cyan
    
    # Get the class definition (methods and properties)
    try {
        $definition = Get-WmiObject -Class $cls -Namespace root\wmi -ErrorAction SilentlyContinue
        if ($definition) {
            Write-Host "  FOUND! Instance(s): $($definition.Count)"
            $definition | ForEach-Object {
                Write-Host "  Instance:"
                $_.PSObject.Properties | ForEach-Object {
                    Write-Host "    $($_.Name) = $($_.Value)"
                }
            }
        } else {
            Write-Host "  No running instances (this is normal for event classes)"
        }
    } catch {
        Write-Host "  Error querying: $($_.Exception.Message)"
    }
    
    # Get class methods via Get-Member
    Write-Host "  Methods/Properties via Get-Member:"
    try {
        $members = Get-WmiObject -Class $cls -Namespace root\wmi -ErrorAction SilentlyContinue | Get-Member -MemberType Method, Property
        $members | ForEach-Object { Write-Host "    $($_.MemberType): $($_.Name)" }
    } catch {
        Write-Host "    Could not get members: $_"
    }
}

Write-Host "`n" + "=" * 60
Write-Host "  Trying to get ALL LENOVO_LIGHTING_DATA instances"
Write-Host "=" * 60

try {
    $data = Get-WmiObject -Query "SELECT * FROM LENOVO_LIGHTING_DATA" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($data) {
        $data | Format-List *
    } else {
        Write-Host "No instances returned."
    }
} catch {
    Write-Host "Query error: $_"
}

Write-Host "`n" + "=" * 60
Write-Host "  Trying LENOVO_LIGHTING_METHOD"
Write-Host "=" * 60

try {
    $method = Get-WmiObject -Query "SELECT * FROM LENOVO_LIGHTING_METHOD" -Namespace root\wmi -ErrorAction SilentlyContinue
    if ($method) {
        Write-Host "Found LENOVO_LIGHTING_METHOD!"
        $method | Format-List *
    } else {
        Write-Host "No instances."
    }
} catch {
    Write-Host "Error: $_"
}

Write-Host "`n" + "=" * 60
Write-Host "  Searching ALL classes with LENOVO_* in root\\wmi"
Write-Host "=" * 60

try {
    $allLenovo = Get-WmiObject -Namespace root\wmi -List | Where-Object { $_.Name -match "^LENOVO_" }
    $allLenovo | ForEach-Object { Write-Host "  $($_.Name)" }
} catch {
    Write-Host "Error: $_"
}

Write-Host "`nDone."

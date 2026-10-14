param([Parameter(Mandatory=$true)][string]$Evidence)

# Verification only: no stop, restart, DB commands or edits to prior evidence.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Elevated local Windows session required to verify scheduler identities.'
}
$previous = Get-Content -LiteralPath $Evidence -Raw -Encoding UTF8 | ConvertFrom-Json
if ($previous.operation -ne 'scheduler_only_stop' -or $previous.mode -ne 'stop' -or
    $previous.project_root -ne $projectRoot -or $previous.restarted -ne $false -or
    @($previous.targets).Count -lt 1) { throw 'Invalid original stop evidence.' }
$age = ([DateTimeOffset]::Now - [DateTimeOffset]::Parse($previous.captured_at)).TotalSeconds
if ($age -lt 0 -or $age -gt 21600) { throw 'Original stop evidence is not recent.' }
$boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()
if ($boot -gt [DateTimeOffset]::Parse($previous.captured_at).UtcDateTime) {
    throw 'Station restarted since the stop attempt.'
}
$processes = @(Get-CimInstance Win32_Process)
$capturedIds = @($previous.targets | ForEach-Object pid)
if (@($processes | Where-Object { $_.ProcessId -in $capturedIds }).Count) { throw 'Captured scheduler PID remains or was reused; inspect.' }
$python = @($processes | Where-Object { $_.Name -match '^pythonw?\.exe$' })
if (@($python | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) {
    throw 'Python process identities are unreadable.'
}
$pattern = '(?:^|[\s"\\/])main\.py(?:[\s"]|$)'
if (@($python | Where-Object {
    $_.CommandLine -match $pattern -and $_.ExecutablePath.StartsWith($projectRoot + '\',[StringComparison]::OrdinalIgnoreCase)
}).Count) { throw 'Project scheduler still exists.' }
$listeners = @(Get-NetTCPConnection -State Listen)
foreach ($port in @(8000,8001,2019)) {
    $prior = @($previous.retained_listeners | Where-Object port -eq $port)
    $owners = @($listeners | Where-Object LocalPort -eq $port | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($prior.Count -ne 1 -or $owners.Count -ne 1 -or $owners[0] -ne $prior[0].pid) {
        throw "Retained listener changed on port $port."
    }
}
$result = [ordered]@{
    operation='scheduler_only_stop'; project_root=$projectRoot; mode='verification'
    captured_at=$previous.captured_at; completed_at=[DateTime]::UtcNow.ToString('o')
    targets=$previous.targets; retained_listeners=$previous.retained_listeners
    stopped=$true; restarted=$false; source_evidence=(Resolve-Path -LiteralPath $Evidence).Path
}
$output = Join-Path $projectRoot ('artifacts/mereni/gis_scheduler_only_stop_verified_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
if (Test-Path -LiteralPath $output) { throw 'Verification evidence already exists.' }
[IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
Write-Output ($result | ConvertTo-Json -Depth 6)
Write-Output "Evidence: $output"

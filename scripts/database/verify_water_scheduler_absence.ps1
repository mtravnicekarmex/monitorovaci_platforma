# Fresh read-only proof when scheduler has already exited. No stop/restart/DB action.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Elevated session required for complete process identity verification.'
}
$task = Get-ScheduledTask -TaskName 'API_dashboard_caddy'
if ([string]$task.State -ne 'Ready' -or -not $task.Settings.Enabled) { throw 'Startup task supervision differs.' }

function Get-AbsenceSnapshot {
    $python = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^pythonw?\.exe$' })
    if (@($python | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) {
        throw 'Unreadable Python process identity.'
    }
    # Match the stricter backup validator, including any other main.py process.
    if (@($python | Where-Object { $_.CommandLine -match '(?:^|[\s"\\/])main\.py(?:[\s"]|$)' }).Count) {
        throw 'Scheduler-like process present; no absence evidence can be issued.'
    }
    $tcp = @(Get-NetTCPConnection -State Listen)
    $protected = @()
    foreach ($portNumber in @(8000,8001,2019)) {
        $owners = @($tcp | Where-Object LocalPort -eq $portNumber | Select-Object -ExpandProperty OwningProcess -Unique)
        if ($owners.Count -ne 1) { throw 'Retained listener missing or ambiguous.' }
        $protected += @{port=$portNumber;pid=$owners[0]}
    }
    return $protected
}

$before = @(Get-AbsenceSnapshot)
$capturedAt = [DateTime]::UtcNow.ToString('o')
Start-Sleep -Seconds 2
$after = @(Get-AbsenceSnapshot)
foreach ($listener in $before) {
    if (-not @($after | Where-Object { $_.port -eq $listener.port -and $_.pid -eq $listener.pid }).Count) {
        throw 'Retained listener changed during verification.'
    }
}
$result = [ordered]@{
    operation='scheduler_only_stop';project_root=$projectRoot;mode='already_absent_verified'
    captured_at=$capturedAt;completed_at=[DateTime]::UtcNow.ToString('o')
    targets=@();observed_scheduler_count=0;stop_performed_by_this_operation=$false
    retained_listeners=$after;stopped=$true;restarted=$false
    qualification='Scheduler was already absent; prior exit cause is not established.'
}
$output = Join-Path $projectRoot ('artifacts/mereni/water_scheduler_already_absent_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
if (Test-Path -LiteralPath $output) { throw 'Evidence already exists.' }
[IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Elevated Windows session required to exclude an existing scheduler.'
}
$pattern = '(?:^|[\s"\\/])main\.py(?:[\s"]|$)'
function Get-SchedulerProcesses {
    $python = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^pythonw?\.exe$' })
    if (@($python | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) { throw 'Python identities unreadable.' }
    return @($python | Where-Object { $_.CommandLine -match $pattern -and $_.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase) })
}
function Get-Listeners {
    return @(Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in @(8000,8001,2019) } | Select-Object LocalPort,OwningProcess -Unique)
}
if (@(Get-SchedulerProcesses).Count) { throw 'Scheduler already present; refusing another start.' }
$before = @(Get-Listeners)
foreach ($port in @(8000,8001,2019)) {
    if (@($before | Where-Object LocalPort -eq $port).Count -ne 1) { throw 'Retained listener not verified.' }
}
$startedAt = Get-Date
$result = [ordered]@{operation='scheduler_only_start';started=$false;fresh_heartbeat=$false;captured_at=[DateTime]::UtcNow.ToString('o')}
try {
    $launcher = Join-Path $projectRoot 'start_api_dashboard.bat'
    Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',('""'+$launcher+'" scheduler"')) -WorkingDirectory $projectRoot -WindowStyle Hidden
    $result.started=$true
    for ($attempt=0; $attempt -lt 30; $attempt++) {
        Start-Sleep -Seconds 1
        $metrics = Get-Content -LiteralPath (Join-Path $projectRoot 'core/scheduler/logs/scheduler_metrics.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($metrics.scheduler_running -and [datetime]$metrics.last_heartbeat -ge $startedAt) {
            $result.fresh_heartbeat=$true
            $result.heartbeat=$metrics.last_heartbeat
            $result.next_quarter_job=$metrics.jobs.quarter_hour_job.next_run
            break
        }
    }
    if (-not $result.fresh_heartbeat) { throw 'Start launched but fresh heartbeat not verified.' }
    $processes=@(Get-SchedulerProcesses)
    $ids=@($processes | ForEach-Object ProcessId)
    if (@($processes | Where-Object { $_.ParentProcessId -notin $ids }).Count -ne 1) { throw 'Expected one scheduler tree.' }
    $result.scheduler_pids=$ids
    $after=@(Get-Listeners)
    foreach ($listener in $before) {
        if (-not @($after | Where-Object { $_.LocalPort -eq $listener.LocalPort -and $_.OwningProcess -eq $listener.OwningProcess }).Count) { throw 'Retained listener changed.' }
    }
    $result.retained_listeners_verified=$true
    $result.status='verified'
} finally {
    $result.completed_at=[DateTime]::UtcNow.ToString('o')
    $output=Join-Path $projectRoot ('artifacts/mereni/gis_scheduler_start_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
    if (Test-Path -LiteralPath $output) { throw 'Start evidence exists.' }
    [IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
    Write-Output ($result | ConvertTo-Json -Depth 5)
}

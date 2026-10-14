param([switch]$Stop)

# Dry-run is the default. Run elevated; never launch replacement processes here.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Elevated Windows session required to verify and stop the application.'
}
$task = Get-ScheduledTask -TaskName 'API_dashboard_caddy'
if ([string]$task.State -ne 'Ready' -or -not $task.Settings.Enabled) { throw 'Startup task is not in the reviewed Ready/enabled state.' }
if (@($task.Triggers).Count -ne 1 -or $task.Triggers[0].CimClass.CimClassName -ne 'MSFT_TaskBootTrigger') { throw 'Unexpected startup triggers; inspect before stopping.' }
if (-not @($task.Actions | Where-Object { $_.Arguments -match 'start_api_dashboard\.bat' -or $_.Execute -match 'start_api_dashboard\.bat' }).Count) { throw 'Unrecognized startup action.' }

function Assert-SchedulerIdle {
    $metrics = Get-Content -LiteralPath (Join-Path $projectRoot 'core/scheduler/logs/scheduler_metrics.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if (-not $metrics.scheduler_running -or -not $metrics.last_heartbeat -or ((Get-Date) - [datetime]$metrics.last_heartbeat).TotalSeconds -gt 120) { throw 'Fresh running scheduler heartbeat required.' }
    $active = @($metrics.jobs.PSObject.Properties | Where-Object { $_.Value.last_started -and (-not $_.Value.last_completed -or [datetime]$_.Value.last_started -gt [datetime]$_.Value.last_completed) })
    if ($active.Count) { throw 'A scheduler job is active; wait for completion.' }
    foreach ($job in $metrics.jobs.PSObject.Properties) {
        if ($job.Value.next_run) {
            $nextRun = [DateTimeOffset]::Parse([string]$job.Value.next_run)
            if (($nextRun - [DateTimeOffset]::Now).TotalSeconds -lt 60) { throw 'A job is imminent or its next-run metadata is stale; inspect before stopping.' }
        }
    }
}
Assert-SchedulerIdle
$processes = @(Get-CimInstance Win32_Process)
$python = @($processes | Where-Object { $_.Name -match '^pythonw?\.exe$' })
$patterns = [ordered]@{
    scheduler = '(?:^|[\s"\\/])main\.py(?:[\s"]|$)'
    api = 'services\.api\.main:app|--log-name\s+api(?:\s|$)'
    dashboard = 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login\.py|--log-name\s+dashboard(?:\s|$)'
}
$groups = [ordered]@{}
foreach ($kind in $patterns.Keys) {
    $matches = @($python | Where-Object { $_.CommandLine -match $patterns[$kind] -and $_.ExecutablePath -and $_.ExecutablePath.StartsWith($projectRoot + '\', [StringComparison]::OrdinalIgnoreCase) })
    # Select the outermost matching project Python process, including log wrappers.
    $matchIds = @($matches | ForEach-Object ProcessId)
    $roots = @($matches | Where-Object {
        $ancestorId = $_.ParentProcessId
        $matchedAncestor = $false
        for ($depth = 0; $depth -lt 32 -and $ancestorId; $depth++) {
            if ($ancestorId -in $matchIds) { $matchedAncestor = $true; break }
            $ancestor = $processes | Where-Object ProcessId -eq $ancestorId | Select-Object -First 1
            if (-not $ancestor) { break }
            $ancestorId = $ancestor.ParentProcessId
        }
        -not $matchedAncestor
    })
    if ($roots.Count -ne 1) { throw "Expected one verified $kind process tree." }
    $tree = @($roots[0])
    for ($generation = 0; $generation -lt 16; $generation++) {
        $ids = @($tree | ForEach-Object ProcessId)
        $children = @($processes | Where-Object { $_.ParentProcessId -in $ids -and $_.ProcessId -notin $ids })
        if (-not $children.Count) { break }
        $tree += $children
    }
    if (@($tree | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath -or $_.Name -notmatch '^pythonw?\.exe$' }).Count) { throw "Unexpected or unreadable child in $kind tree." }
    $groups[$kind] = $tree
}
$listeners = @(Get-NetTCPConnection -State Listen)
foreach ($entry in @(@{kind='api';port=8000},@{kind='dashboard';port=8001})) {
    $owners = @($listeners | Where-Object LocalPort -eq $entry.port | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($owners.Count -ne 1 -or $owners[0] -notin @($groups[$entry.kind] | ForEach-Object ProcessId)) { throw 'Listener identity does not match the verified process tree.' }
}
$result = [ordered]@{ captured_at=[DateTime]::UtcNow.ToString('o'); mode=if($Stop){'stop'}else{'dry_run'}; trees=@{}; caddy_retained=$true; restarted=$false; stopped=$false }
foreach ($kind in $groups.Keys) { $result.trees[$kind] = @($groups[$kind] | ForEach-Object { @{pid=$_.ProcessId;parent_pid=$_.ParentProcessId;creation_time=$_.CreationDate.ToUniversalTime().ToString('o')} }) }
if (-not $Stop) { Write-Output ($result | ConvertTo-Json -Depth 7); return }

# Recheck close to the stop operation; stop scheduler first to prevent a new job.
Assert-SchedulerIdle
try {
    foreach ($kind in @('scheduler','dashboard','api')) {
        # Stop the outer wrapper first, then its captured children; it cannot
        # supervise or restart the remaining children once removed.
        foreach ($targetProcess in $groups[$kind]) {
            $current = Get-CimInstance Win32_Process -Filter "ProcessId=$($targetProcess.ProcessId)"
            if (-not $current) { continue }
            if ($current.CreationDate -ne $targetProcess.CreationDate -or $current.CommandLine -ne $targetProcess.CommandLine -or $current.ExecutablePath -ne $targetProcess.ExecutablePath) { throw 'Process identity changed; refusing a stale PID.' }
            Stop-Process -Id $current.ProcessId -Force
        }
    }
    $remainingIds = @($groups.Values | ForEach-Object { $_ } | ForEach-Object ProcessId)
    if (@(Get-Process | Where-Object Id -in $remainingIds).Count) { throw 'A captured application process remains.' }
    if (@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object LocalPort -in @(8000,8001)).Count) { throw 'API/dashboard listener remains or reappeared.' }
    $remainingScheduler = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^pythonw?\.exe$' -and $_.CommandLine -match $patterns.scheduler -and $_.ExecutablePath -and $_.ExecutablePath.StartsWith($projectRoot + '\',[StringComparison]::OrdinalIgnoreCase) })
    if ($remainingScheduler.Count) { throw 'Scheduler reappeared.' }
    $result.stopped = $true
} finally {
    $result.completed_at = [DateTime]::UtcNow.ToString('o')
    $output = Join-Path $projectRoot ('artifacts/mereni/gis_application_stop_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.json')
    [IO.File]::WriteAllText($output, ($result | ConvertTo-Json -Depth 7), [Text.UTF8Encoding]::new($false))
    Write-Output ($result | ConvertTo-Json -Depth 7)
}

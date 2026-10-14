param([switch]$Stop, [string]$Confirm)

# Local application scheduler only. No DB commands, remote process control,
# API/dashboard stop, task modification or automatic restart.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if ($Stop -and $Confirm -cne 'STOP_SCHEDULER_ONLY') {
    throw 'Separate explicit authorization required; pass -Confirm STOP_SCHEDULER_ONLY only after approval.'
}
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Elevated local Windows session required to inspect scheduler identities.'
}
$task=Get-ScheduledTask -TaskName 'API_dashboard_caddy'
if ([string]$task.State -ne 'Ready' -or -not $task.Settings.Enabled) { throw 'Startup task is not Ready/enabled; inspect supervision before stopping.' }
if (@($task.Triggers).Count -ne 1 -or $task.Triggers[0].CimClass.CimClassName -ne 'MSFT_TaskBootTrigger') { throw 'Unexpected startup task trigger.' }
if (-not @($task.Actions | Where-Object { $_.Arguments -match 'start_api_dashboard\.bat' -or $_.Execute -match 'start_api_dashboard\.bat' }).Count) { throw 'Unrecognized startup launcher.' }
$schedulerPattern = '(?:^|[\s"\\/])main\.py(?:[\s"]|$)'
$scheduleSource = Get-Content -LiteralPath (Join-Path $projectRoot 'core/scheduler/job_schedule.py') -Raw -Encoding UTF8
$registeredIds = @([regex]::Matches($scheduleSource, 'id\s*=\s*"([^"]+)"') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique)
if (-not $registeredIds.Count -or 'quarter_hour_job' -notin $registeredIds) { throw 'Cannot verify current schedule IDs.' }
$metricsSource = Get-Content -LiteralPath (Join-Path $projectRoot 'core/scheduler/metrics.py') -Raw -Encoding UTF8
$heartbeatIntervalMatch = [regex]::Match($metricsSource, '(?m)^SCHEDULER_HEARTBEAT_TTL_SECONDS\s*=\s*(\d+)\s*$')
if (-not $heartbeatIntervalMatch.Success) { throw 'Cannot verify scheduler heartbeat interval.' }
$heartbeatIntervalSeconds = [int]$heartbeatIntervalMatch.Groups[1].Value
if ($heartbeatIntervalSeconds -lt 1 -or $heartbeatIntervalSeconds -gt 300) { throw 'Unexpected scheduler heartbeat interval; review before stopping.' }
# The scheduler sleeps for this interval between heartbeats; allow 30 seconds
# for timing jitter, while retaining all idle, identity and next-run checks.
$heartbeatMaxAgeSeconds = $heartbeatIntervalSeconds + 30

function Assert-SchedulerIdle {
    $metrics = Get-Content -LiteralPath (Join-Path $projectRoot 'core/scheduler/logs/scheduler_metrics.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $heartbeatAge = ((Get-Date) - [datetime]$metrics.last_heartbeat).TotalSeconds
    if (-not $metrics.scheduler_running -or -not $metrics.last_heartbeat -or $heartbeatAge -lt -5 -or $heartbeatAge -gt $heartbeatMaxAgeSeconds) {
        throw 'Fresh running scheduler heartbeat required.'
    }
    $active = @($metrics.jobs.PSObject.Properties | Where-Object {
        $_.Value.last_started -and (-not $_.Value.last_completed -or [datetime]$_.Value.last_started -gt [datetime]$_.Value.last_completed)
    })
    if ($active.Count) { throw 'Scheduler work is active or has an unmatched start; do not stop.' }
    # Old hourly_job next_run is historical and no longer in job_schedule.py.
    foreach ($jobId in $registeredIds) {
        $jobProperty = $metrics.jobs.PSObject.Properties[$jobId]
        if (-not $jobProperty -or -not $jobProperty.Value.next_run) { throw "Missing next_run for registered job $jobId." }
        $nextRun = [DateTimeOffset]::Parse([string]$jobProperty.Value.next_run)
        if (($nextRun - [DateTimeOffset]::Now).TotalSeconds -lt 90) { throw "Registered job $jobId is imminent or has stale next_run." }
    }
}

function Get-ProtectedListeners {
    $all = @(Get-NetTCPConnection -State Listen -ErrorAction Stop)
    $result = @()
    foreach ($portNumber in @(8000,8001,2019)) {
        $owners = @($all | Where-Object LocalPort -eq $portNumber | Select-Object -ExpandProperty OwningProcess -Unique)
        if ($owners.Count -ne 1) { throw "Expected one retained listener owner on port $portNumber." }
        $result += @{port=$portNumber;pid=$owners[0]}
    }
    return $result
}

Assert-SchedulerIdle
$processes = @(Get-CimInstance Win32_Process)
$python = @($processes | Where-Object { $_.Name -match '^pythonw?\.exe$' })
if (@($python | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) { throw 'Python process identities are unreadable.' }
$matches = @($python | Where-Object {
    $_.CommandLine -match $schedulerPattern -and
    $_.ExecutablePath.StartsWith($projectRoot + '\',[StringComparison]::OrdinalIgnoreCase)
})
$matchIds = @($matches | ForEach-Object ProcessId)
$roots = @($matches | Where-Object {
    $ancestorId = $_.ParentProcessId
    $matchedAncestor = $false
    for ($depth=0; $depth -lt 32 -and $ancestorId; $depth++) {
        if ($ancestorId -in $matchIds) { $matchedAncestor=$true; break }
        $ancestor = $processes | Where-Object ProcessId -eq $ancestorId | Select-Object -First 1
        if (-not $ancestor) { break }
        $ancestorId=$ancestor.ParentProcessId
    }
    -not $matchedAncestor
})
if ($roots.Count -ne 1) { throw 'Expected one project scheduler process tree.' }
$tree=@($roots[0])
for ($generation=0; $generation -lt 16; $generation++) {
    $ids=@($tree | ForEach-Object ProcessId)
    $children=@($processes | Where-Object { $_.ParentProcessId -in $ids -and $_.ProcessId -notin $ids })
    if (-not $children.Count) { break }
    $tree += $children
}
$finalIds=@($tree | ForEach-Object ProcessId)
if (@($processes | Where-Object { $_.ParentProcessId -in $finalIds -and $_.ProcessId -notin $finalIds }).Count) {
    throw 'Scheduler descendants exceed the inspected tree depth.'
}
if (@($tree | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath -or $_.Name -notmatch '^pythonw?\.exe$' -or $_.CommandLine -notmatch $schedulerPattern }).Count) {
    throw 'Unexpected scheduler descendant; inspect instead of stopping.'
}
$protected=@(Get-ProtectedListeners)
if (@($protected | Where-Object { $_.pid -in @($tree | ForEach-Object ProcessId) }).Count) { throw 'Scheduler tree overlaps protected API/dashboard/Caddy listeners.' }
$result=[ordered]@{
    operation='scheduler_only_stop'; project_root=$projectRoot
    captured_at=[DateTime]::UtcNow.ToString('o'); mode=if($Stop){'stop'}else{'dry_run'}
    targets=@($tree | ForEach-Object { @{pid=$_.ProcessId;parent_pid=$_.ParentProcessId;creation_time=$_.CreationDate.ToUniversalTime().ToString('o')} })
    retained_listeners=$protected; stopped=$false; restarted=$false
}
if (-not $Stop) { Write-Output ($result | ConvertTo-Json -Depth 6); return }
Assert-SchedulerIdle
try {
    foreach ($targetProcess in $tree) {
        $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($targetProcess.ProcessId)"
        if (-not $current) { continue }
        if ($current.CreationDate -ne $targetProcess.CreationDate -or $current.CommandLine -ne $targetProcess.CommandLine -or $current.ExecutablePath -ne $targetProcess.ExecutablePath) {
            throw 'Scheduler identity changed; stale PID refused.'
        }
        Stop-Process -Id $current.ProcessId -Force
        if (Get-Process -Id $current.ProcessId -ErrorAction SilentlyContinue) {
            try {
                Wait-Process -Id $current.ProcessId -Timeout 5 -ErrorAction Stop
            } catch {
                # Exit between Get-Process and Wait-Process is successful exit.
                # Keep timeout/access errors if the process still exists.
                if (Get-Process -Id $current.ProcessId -ErrorAction SilentlyContinue) { throw }
            }
        }
    }
    $after=@(Get-CimInstance Win32_Process)
    if (@($after | Where-Object { $_.ProcessId -in @($tree | ForEach-Object ProcessId) }).Count) { throw 'Captured scheduler process remains.' }
    $pythonAfter=@($after | Where-Object { $_.Name -match '^pythonw?\.exe$' })
    if (@($pythonAfter | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) { throw 'Cannot verify scheduler absence.' }
    if (@($pythonAfter | Where-Object { $_.CommandLine -match $schedulerPattern -and $_.ExecutablePath.StartsWith($projectRoot + '\',[StringComparison]::OrdinalIgnoreCase) }).Count) {
        throw 'Scheduler reappeared.'
    }
    $retained=@(Get-ProtectedListeners)
    foreach ($before in $protected) {
        if (-not @($retained | Where-Object { $_.port -eq $before.port -and $_.pid -eq $before.pid }).Count) {
            throw 'A retained API/dashboard/Caddy listener changed.'
        }
    }
    $result.stopped=$true
} finally {
    $result.completed_at=[DateTime]::UtcNow.ToString('o')
    $directory=Join-Path $projectRoot 'artifacts/mereni'
    $output=Join-Path $directory ('gis_scheduler_only_stop_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
    if (Test-Path -LiteralPath $output) { throw 'Stop evidence already exists.' }
    [IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
    Write-Output ($result | ConvertTo-Json -Depth 6)
}

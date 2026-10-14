param([switch]$Restart)

$ErrorActionPreference = 'Stop'
$schedulerRoot = Split-Path -Parent $PSScriptRoot
$schedulerMetricsPath = Join-Path $schedulerRoot 'core/scheduler/logs/scheduler_metrics.json'
$schedulerResultDir = Join-Path $schedulerRoot 'artifacts/scheduler'
$schedulerResultPath = Join-Path $schedulerResultDir 'restart_main_scheduler_result.json'

function Get-ProjectSchedulerProcesses {
    $pythonProcesses = @(Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^(pythonw?|py)\.exe$'
    })
    if (@($pythonProcesses | Where-Object { -not $_.CommandLine }).Count -gt 0) {
        throw 'Cannot inspect Python processes; administrator rights are required.'
    }
    $mainProcesses = @($pythonProcesses | Where-Object {
        $_.CommandLine -match '(?i)(?:^|\s|["\\/])main\.py(?:"|\s|$)'
    })
    $launchers = @($mainProcesses | Where-Object {
        $_.ExecutablePath -and $_.ExecutablePath.StartsWith(
            $schedulerRoot + '\', [StringComparison]::OrdinalIgnoreCase
        )
    })
    if ($launchers.Count -ne 1) { throw 'Expected exactly one project scheduler launcher.' }
    $launcherIds = @($launchers | ForEach-Object { $_.ProcessId })
    return @($mainProcesses | Where-Object {
        $_.ProcessId -in $launcherIds -or $_.ParentProcessId -in $launcherIds
    })
}

function Assert-NoActiveSchedulerJob {
    $metrics = Get-Content -LiteralPath $schedulerMetricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $activeJobs = @($metrics.jobs.PSObject.Properties | Where-Object {
        $_.Value.last_started -and (-not $_.Value.last_completed -or
            [datetime]$_.Value.last_started -gt [datetime]$_.Value.last_completed)
    })
    if ($activeJobs.Count -gt 0) { throw 'A job has an unmatched start; restart deferred.' }
}

$targetProcesses = @(Get-ProjectSchedulerProcesses)
Assert-NoActiveSchedulerJob
if (-not $Restart) {
    Write-Output 'Dry run: one project scheduler process tree found; no active job.'
    return
}

[void][System.IO.Directory]::CreateDirectory($schedulerResultDir)
$result = [ordered]@{ status = 'stopping'; restart_launched = $false; fresh_heartbeat = $false }
$stopped = $false
try {
    $stopped = $true
    foreach ($targetProcess in ($targetProcesses | Sort-Object ParentProcessId -Descending)) {
        Stop-Process -Id $targetProcess.ProcessId -Force -ErrorAction SilentlyContinue
    }
    foreach ($targetProcess in $targetProcesses) {
        if (Get-Process -Id $targetProcess.ProcessId -ErrorAction SilentlyContinue) {
            Wait-Process -Id $targetProcess.ProcessId -Timeout 10 -ErrorAction SilentlyContinue
        }
        if (Get-Process -Id $targetProcess.ProcessId -ErrorAction SilentlyContinue) {
            throw 'Original scheduler process is still present.'
        }
    }
} catch { $result.status = 'stop_failed' }
finally {
    if ($stopped) {
        try {
            foreach ($targetProcess in $targetProcesses) {
                if (Get-Process -Id $targetProcess.ProcessId -ErrorAction SilentlyContinue) {
                    throw 'Original scheduler process remains; refusing a second start.'
                }
            }
            $restartTime = Get-Date
            $launcher = Join-Path $schedulerRoot 'start_api_dashboard.bat'
            Start-Process -FilePath $env:ComSpec -ArgumentList @(
                '/d', '/c', ('""' + $launcher + '" scheduler"')
            ) -WorkingDirectory $schedulerRoot -WindowStyle Hidden
            $result.restart_launched = $true
            for ($attempt = 0; $attempt -lt 20; $attempt++) {
                Start-Sleep -Seconds 1
                $metrics = Get-Content -LiteralPath $schedulerMetricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
                if ($metrics.scheduler_running -and [datetime]$metrics.last_heartbeat -ge $restartTime) {
                    $result.fresh_heartbeat = $true
                    $result.status = 'restarted'
                    $result.quarter_hour_next_run = $metrics.jobs.quarter_hour_job.next_run
                    break
                }
            }
            if (-not $result.fresh_heartbeat) { $result.status = 'heartbeat_not_verified' }
        } catch { $result.status = 'restart_not_verified' }
    }
    [System.IO.File]::WriteAllText(
        $schedulerResultPath, ($result | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false)
    )
}
Write-Output ($result | ConvertTo-Json -Compress)

param([switch]$Apply, [switch]$RestartScheduler)

$ErrorActionPreference = 'Stop'
$repairRoot = Split-Path -Parent $PSScriptRoot
$repairMetricsPath = Join-Path $repairRoot 'core/scheduler/logs/scheduler_metrics.json'
$testStarts = [ordered]@{
    monthly_job = '2026-10-08T09:13:12.830781'
    daily_vodomery_branch_report_job = '2026-10-08T09:13:12.837156'
    weekly_job = '2026-10-08T09:13:13.004136'
    smartfuelpass_weekly_report_job = '2026-10-08T09:13:13.009423'
}

function Assert-SchedulerStopped {
    $pythonProcesses = @(Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^(pythonw?|py)\.exe$'
    })
    if (@($pythonProcesses | Where-Object { -not $_.CommandLine }).Count -gt 0) {
        throw 'Cannot inspect all Python processes. Run the repair with administrator rights.'
    }
    $schedulerProcesses = @($pythonProcesses | Where-Object {
        $_.CommandLine -match '(?i)\bmain\.py\b|core[\\/]scheduler[\\/]scheduler\.py|\bcore\.scheduler\.scheduler\b'
    })
    if ($schedulerProcesses.Count -gt 0) {
        throw 'Scheduler process is present. Stop it before applying the repair.'
    }
}

if ($RestartScheduler) {
    $restartResultDir = Join-Path $repairRoot 'artifacts/scheduler/repairs'
    [void][System.IO.Directory]::CreateDirectory($restartResultDir)
    $restartResultPath = Join-Path $restartResultDir 'test_start_repair_result_2026_10_08.json'
    $restartResult = [ordered]@{ repair_applied = $false; scheduler_restarted = $false; status = 'preflight' }
    $schedulerWasStopped = $false
    $schedulerLauncher = Join-Path $repairRoot 'start_api_dashboard.bat'
    try {
        # Validate the exact four changes before interrupting the scheduler.
        & $PSCommandPath
        $pythonProcesses = @(Get-CimInstance Win32_Process | Where-Object {
            $_.Name -match '^(pythonw?|py)\.exe$'
        })
        if (@($pythonProcesses | Where-Object { -not $_.CommandLine }).Count -gt 0) {
            throw 'Process inspection unavailable.'
        }
        $mainProcesses = @($pythonProcesses | Where-Object {
            $_.CommandLine -match '(?i)(?:^|\s|["\\/])main\.py(?:"|\s|$)'
        })
        $projectLaunchers = @($mainProcesses | Where-Object {
            $_.ExecutablePath -and $_.ExecutablePath.StartsWith(
                $repairRoot + '\', [StringComparison]::OrdinalIgnoreCase
            )
        })
        $projectLauncherIds = @($projectLaunchers | ForEach-Object { $_.ProcessId })
        $targetProcesses = @($mainProcesses | Where-Object {
            $_.ProcessId -in $projectLauncherIds -or $_.ParentProcessId -in $projectLauncherIds
        })
        if ($projectLaunchers.Count -ne 1 -or $targetProcesses.Count -lt 1) {
            throw 'Expected one project scheduler launcher.'
        }
        $liveMetrics = Get-Content -LiteralPath $repairMetricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $activeJobs = @($liveMetrics.jobs.PSObject.Properties | Where-Object {
            $_.Name -notin $testStarts.Keys -and $_.Value.last_started -and
            (-not $_.Value.last_completed -or
             [datetime]$_.Value.last_started -gt [datetime]$_.Value.last_completed)
        })
        if ($activeJobs.Count -gt 0) { throw 'A non-test job has an unmatched start; stop deferred.' }

        # Stop the interpreter first; its venv launcher normally exits with it.
        $schedulerWasStopped = $true
        foreach ($targetProcess in ($targetProcesses | Sort-Object ParentProcessId -Descending)) {
            Stop-Process -Id $targetProcess.ProcessId -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Seconds 1
        Assert-SchedulerStopped
        & $PSCommandPath -Apply
        $restartResult.repair_applied = $true
    } catch {
        $restartResult.status = if ($schedulerWasStopped) { 'repair_failed' } else { 'preflight_failed' }
    } finally {
        if ($schedulerWasStopped) {
            try {
                Start-Process -FilePath $env:ComSpec -ArgumentList @(
                    '/d', '/c', ('""' + $schedulerLauncher + '" scheduler"')
                ) -WorkingDirectory $repairRoot -WindowStyle Hidden
                $restartResult.scheduler_restarted = $true
                if ($restartResult.repair_applied) { $restartResult.status = 'repaired_and_restart_launched' }
            } catch { $restartResult.status = 'restart_failed' }
        }
        [System.IO.File]::WriteAllText(
            $restartResultPath, ($restartResult | ConvertTo-Json),
            [System.Text.UTF8Encoding]::new($false)
        )
    }
    Write-Output ($restartResult | ConvertTo-Json -Compress)
    return
}

if ($Apply) { Assert-SchedulerStopped }
$originalHash = (Get-FileHash -LiteralPath $repairMetricsPath -Algorithm SHA256).Hash
$repairMetrics = Get-Content -LiteralPath $repairMetricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($jobId in $testStarts.Keys) {
    $jobMetric = $repairMetrics.jobs.$jobId
    if ($null -eq $jobMetric -or $jobMetric.last_started -cne $testStarts[$jobId] -or
        $jobMetric.last_status -cne 'success' -or -not $jobMetric.last_completed -or
        [datetime]$jobMetric.last_completed -ge [datetime]$jobMetric.last_started) {
        throw "Repair precondition failed for $jobId; no file has been changed."
    }
}

if (-not $Apply) {
    Write-Output 'Dry run: four exact test start timestamps match. No state changed.'
    Write-Output 'Apply requires the main scheduler to be stopped. All other metrics are preserved.'
    return
}

# Clear only the four known test starts; retain real completion/outcome evidence.
foreach ($jobId in $testStarts.Keys) { $repairMetrics.jobs.$jobId.last_started = $null }
$backupDir = Join-Path $repairRoot 'core/scheduler/logs/repairs'
[void][System.IO.Directory]::CreateDirectory($backupDir)
$repairStamp = Get-Date -Format 'yyyyMMdd_HHmmss_fffffff'
$backupPath = Join-Path $backupDir "metrics_before_test_start_repair_$repairStamp.json"
$tempPath = Join-Path (Split-Path -Parent $repairMetricsPath) "metrics_repair_$repairStamp.tmp"
try {
    [System.IO.File]::WriteAllText(
        $tempPath, ($repairMetrics | ConvertTo-Json -Depth 100),
        [System.Text.UTF8Encoding]::new($false)
    )
    Assert-SchedulerStopped
    if ((Get-FileHash -LiteralPath $repairMetricsPath -Algorithm SHA256).Hash -cne $originalHash) {
        throw 'Metrics changed during repair preparation; no replacement performed.'
    }
    [System.IO.File]::Replace($tempPath, $repairMetricsPath, $backupPath)
    Write-Output 'Repaired four test start timestamps; original metrics retained in the local repair backup.'
} finally {
    if (Test-Path -LiteralPath $tempPath) { Remove-Item -LiteralPath $tempPath }
}

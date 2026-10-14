param([string]$OutputPath)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
$processes = @(Get-CimInstance Win32_Process)
$listeners = @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue)
$runtime = @($processes | Where-Object { $_.Name -match '^(pythonw?|py|caddy)\.exe$' })
$facts = [ordered]@{
    captured_at = [DateTime]::UtcNow.ToString('o')
    mode = 'read_only_inspection'
    elevated = $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    processes = @()
    startup_task = $null
    scheduler = $null
}
foreach ($process in $runtime) {
    $kind = 'unclassified'
    if ($process.CommandLine -match '(?:^|[\s"\\/])main\.py(?:[\s"]|$)') { $kind = 'scheduler' }
    elseif ($process.CommandLine -match 'services\.api\.main:app|--log-name\s+api') { $kind = 'api' }
    elseif ($process.CommandLine -match 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login\.py|--log-name\s+dashboard') { $kind = 'dashboard' }
    elseif ($process.Name -eq 'caddy.exe' -or $process.CommandLine -match '--log-name\s+caddy') { $kind = 'caddy' }
    $facts.processes += [ordered]@{
        pid = $process.ProcessId
        parent_pid = $process.ParentProcessId
        name = $process.Name
        kind = $kind
        command_readable = [bool]$process.CommandLine
        executable_readable = [bool]$process.ExecutablePath
        project_executable = [bool]($process.ExecutablePath -and $process.ExecutablePath.StartsWith($projectRoot + '\', [StringComparison]::OrdinalIgnoreCase))
        creation_time = if ($process.CreationDate) { $process.CreationDate.ToUniversalTime().ToString('o') } else { $null }
        ports = @($listeners | Where-Object { $_.OwningProcess -eq $process.ProcessId -and $_.LocalPort -in @(8000,8001,2019,80,443) } | Select-Object -ExpandProperty LocalPort -Unique)
    }
}
try {
    $task = Get-ScheduledTask -TaskName 'API_dashboard_caddy' -ErrorAction Stop
    $info = $task | Get-ScheduledTaskInfo
    $facts.startup_task = [ordered]@{
        name = $task.TaskName
        path = $task.TaskPath
        state = [string]$task.State
        enabled = $task.Settings.Enabled
        restart_count = $task.Settings.RestartCount
        restart_interval = $task.Settings.RestartInterval
        execution_time_limit = $task.Settings.ExecutionTimeLimit
        multiple_instances = [string]$task.Settings.MultipleInstances
        run_level = [string]$task.Principal.RunLevel
        action_count = @($task.Actions).Count
        action_uses_project_launcher = [bool](@($task.Actions | Where-Object { $_.Arguments -match 'start_api_dashboard\.bat' -or $_.Execute -match 'start_api_dashboard\.bat' }).Count)
        triggers = @($task.Triggers | ForEach-Object { $_.CimClass.CimClassName })
        last_result = $info.LastTaskResult
    }
} catch {
    $facts.startup_task = @{ inspection_failed = $true; error_type = $_.Exception.GetType().Name }
}
$metricsPath = Join-Path $projectRoot 'core/scheduler/logs/scheduler_metrics.json'
$metrics = Get-Content -LiteralPath $metricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
$facts.scheduler = [ordered]@{
    running = $metrics.scheduler_running
    heartbeat = $metrics.last_heartbeat
    active_jobs = @($metrics.jobs.PSObject.Properties | Where-Object {
        $_.Value.last_started -and (-not $_.Value.last_completed -or [datetime]$_.Value.last_started -gt [datetime]$_.Value.last_completed)
    } | ForEach-Object { $_.Name })
}
$serialized = $facts | ConvertTo-Json -Depth 8
if ($OutputPath) {
    $resolvedOutput = [IO.Path]::GetFullPath($OutputPath)
    $approvedDirectory = [IO.Path]::GetFullPath((Join-Path $projectRoot 'artifacts/mereni')) + '\'
    if (-not $resolvedOutput.StartsWith($approvedDirectory, [StringComparison]::OrdinalIgnoreCase)) { throw 'Inspection output must be under artifacts/mereni.' }
    if (Test-Path -LiteralPath $resolvedOutput) { throw 'Inspection output already exists.' }
    [IO.File]::WriteAllText($resolvedOutput, $serialized, [Text.UTF8Encoding]::new($false))
}
Write-Output $serialized

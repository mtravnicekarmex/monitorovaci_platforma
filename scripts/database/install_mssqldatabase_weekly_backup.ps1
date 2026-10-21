param(
    [switch]$Prepare,
    [switch]$Apply,
    [string]$Confirm
)

$ErrorActionPreference = 'Stop'
if ($Prepare -and $Apply) { throw 'Choose Prepare or Apply.' }
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$backupScript = Join-Path $PSScriptRoot 'backup_mssqldatabase.py'
$taskName = 'MonitorovaciPlatforma_MSSQLDatabase_Weekly'
$task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $Prepare -and -not $Apply) {
    [pscustomobject]@{
        operation = 'install_mssqldatabase_weekly_backup'
        mode = 'dry_run'
        task_exists = if ($isAdmin) { [bool]$task } else { $null }
        backup_targets = 'DBBACKUP1 and DBBACKUP2 from .env; private mssqldatabase child in each'
        proposed_schedule = 'Sunday 04:30 local time; start when available'
        proposed_principal = 'SYSTEM'
        postgres_task_unchanged = $true
        backup_taken = $false
    } | ConvertTo-Json
    return
}

if ($Prepare) {
    $preparedOutput = & $python $backupScript prepare
    if ($LASTEXITCODE -ne 0) { throw 'MSSQLDATABASE backup directory preparation failed.' }
    $prepared = $preparedOutput | ConvertFrom-Json
    if ($prepared.status -ne 'prepared' -or -not $prepared.local_ready -or -not $prepared.remote_ready) {
        throw 'Both MSSQLDATABASE backup targets must be prepared.'
    }
    [pscustomobject]@{
        operation = 'install_mssqldatabase_weekly_backup'
        mode = 'prepare'
        status = 'ready'
        task_registered = $false
    } | ConvertTo-Json
    return
}

if ($Confirm -cne 'REGISTER_MSSQLDATABASE_WEEKLY_BACKUP') { throw 'Exact Apply confirmation required.' }
if (-not $isAdmin) {
    throw 'Elevation required to register a SYSTEM Scheduled Task.'
}
if ($task) { throw 'Scheduled Task already exists; no overwrite.' }

$preflightOutput = & $python $backupScript preflight
if ($LASTEXITCODE -ne 0) { throw 'MSSQLDATABASE backup preflight failed.' }
$preflight = $preflightOutput | ConvertFrom-Json
if ($preflight.status -ne 'ready' -or $preflight.copies_planned -ne 2) {
    throw 'Both MSSQLDATABASE backup targets must be ready.'
}

$arguments = '"{0}" run --confirm RUN_MSSQLDATABASE_BACKUP' -f $backupScript
$action = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory $projectRoot
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Sunday -At '04:30'
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2)
$null = Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'Two-copy weekly native COPY_ONLY MSSQL database backup with checksum; no rotation.'
$registered = Get-ScheduledTask -TaskName $taskName -ErrorAction Stop
if ($registered.Principal.UserId -ne 'SYSTEM') { throw 'Registered task principal mismatch.' }

$started = Get-Date
Start-ScheduledTask -TaskName $taskName
$deadline = $started.AddMinutes(45)
do {
    Start-Sleep -Seconds 2
    $current = Get-ScheduledTask -TaskName $taskName -ErrorAction Stop
    $info = Get-ScheduledTaskInfo -TaskName $taskName -ErrorAction Stop
    if ($info.LastRunTime -ge $started.AddSeconds(-2) -and $current.State -ne 'Running') { break }
} while ((Get-Date) -lt $deadline)
if ($info.LastRunTime -lt $started.AddSeconds(-2) -or $current.State -eq 'Running') {
    throw 'Initial SYSTEM MSSQL backup run did not complete within 45 minutes; registration remains for inspection.'
}
if ($info.LastTaskResult -ne 0) {
    throw 'Initial SYSTEM MSSQL backup run failed; registration remains for inspection.'
}
[pscustomobject]@{
    operation = 'install_mssqldatabase_weekly_backup'
    mode = 'apply'
    status = 'registered_and_initial_backup_verified'
    task_name = $taskName
    schedule = 'Sunday 04:30 local time'
    postgres_task_unchanged = $true
    backup_taken = $true
} | ConvertTo-Json

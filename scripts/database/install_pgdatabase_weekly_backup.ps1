param(
    [switch]$Prepare,
    [switch]$Apply,
    [string]$Confirm
)

$ErrorActionPreference = 'Stop'
if ($Prepare -and $Apply) { throw 'Choose Prepare or Apply.' }
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$backupScript = Join-Path $PSScriptRoot 'backup_pgdatabase.py'
$clientDir = Join-Path $env:LOCALAPPDATA 'monitorovaci_platforma\tools\postgresql-18.2\client'
$taskName = 'MonitorovaciPlatforma_PGDatabase_Weekly'
$task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue

if (-not $Prepare -and -not $Apply) {
    [pscustomobject]@{
        operation = 'install_pgdatabase_weekly_backup'
        mode = 'dry_run'
        task_exists = [bool]$task
        backup_targets = 'DBBACKUP1 and DBBACKUP2 from .env; private pgdatabase child in each'
        proposed_schedule = 'Sunday 03:30 local time; start when available'
        proposed_principal = 'SYSTEM'
        backup_taken = $false
    } | ConvertTo-Json
    return
}

if ($Apply) {
    if ($Confirm -cne 'REGISTER_PGDATABASE_WEEKLY_BACKUP') { throw 'Exact Apply confirmation required.' }
    $identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
    if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Elevation required to register a SYSTEM Scheduled Task.'
    }
    if ($task) { throw 'Scheduled Task already exists; no overwrite.' }
}

$prepareOutput = & $python $backupScript prepare --client-dir $clientDir
if ($LASTEXITCODE -ne 0) { throw 'PGDATABASE backup directory preparation failed.' }
$prepared = $prepareOutput | ConvertFrom-Json

if ($Prepare) {
    [pscustomobject]@{operation='install_pgdatabase_weekly_backup';mode='prepare';status='ready';primary_ready=$prepared.primary_ready;secondary_ready=$prepared.secondary_ready;task_registered=$false} | ConvertTo-Json
    return
}
if (-not $prepared.secondary_ready) { throw 'DBBACKUP2 is unavailable; weekly task not registered.' }
$preflightOutput = & $python $backupScript preflight --client-dir $clientDir
if ($LASTEXITCODE -ne 0) { throw 'PGDATABASE backup preflight failed.' }
$preflight = $preflightOutput | ConvertFrom-Json
if ($preflight.status -ne 'ready' -or -not $preflight.secondary_ready) { throw 'Both backup targets must be ready.' }

$arguments = '"{0}" run --purpose weekly --confirm RUN_PGDATABASE_BACKUP --client-dir "{1}"' -f $backupScript, $clientDir
$action = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory $projectRoot
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Sunday -At '03:30'
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2)
$null = Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'Verified weekly logical backup of PGDATABASE; no rotation.'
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
    throw 'Initial task run did not complete within 45 minutes; registration remains for inspection.'
}
if ($info.LastTaskResult -ne 0) {
    throw 'Initial SYSTEM backup run failed; registration remains for inspection.'
}
[pscustomobject]@{
    operation = 'install_pgdatabase_weekly_backup'
    mode = 'apply'
    status = 'registered_and_initial_backup_verified'
    task_name = $taskName
    schedule = 'Sunday 03:30 local time'
    backup_taken = $true
} | ConvertTo-Json

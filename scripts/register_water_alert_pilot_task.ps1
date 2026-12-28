# Register from the main workstation under the same account as the local agents.
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$runner = (Resolve-Path (Join-Path $project '.venv\Scripts\pythonw.exe')).Path
$name = 'WaterAlertPilotDaily'
$firstRun = (Get-Date).Date.AddHours(8)
if ($firstRun -le (Get-Date)) {
    $firstRun = $firstRun.AddDays(1)
}
$action = New-ScheduledTaskAction -Execute $runner -Argument '-m local_monitoring_agents.water_pilot_email daily' -WorkingDirectory $project
$trigger = New-ScheduledTaskTrigger -Daily -At $firstRun
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 15) -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'Water alert pilot. Daily summary for the Outlook sender mailbox.' | Out-Null

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$result = [ordered]@{operation='water_scheduler_stop_inspection';captured_at=[DateTime]::UtcNow.ToString('o');processes=@();dry_run_passed=$false;guard_category='unknown'}
try {
    $all = @(Get-CimInstance Win32_Process)
    $matches = @($all | Where-Object { $_.Name -match '^pythonw?\.exe$' -and $_.CommandLine -match '(?:^|[\s"\\/])main\.py(?:[\s"]|$)' -and $_.ExecutablePath.StartsWith($projectRoot + '\',[StringComparison]::OrdinalIgnoreCase) })
    $result.processes = @($matches | ForEach-Object {
        $processInfo = Get-Process -Id $_.ProcessId
        $threadGroups = @($processInfo.Threads | Group-Object ThreadState | ForEach-Object { @{state=[string]$_.Name;count=$_.Count} })
        @{pid=$_.ProcessId;parent_pid=$_.ParentProcessId;creation_time=$_.CreationDate.ToUniversalTime().ToString('o');cpu_seconds=$processInfo.CPU;thread_states=$threadGroups}
    })
    try {
        & (Join-Path $PSScriptRoot 'stop_gis_scheduler.ps1') | Out-Null
        $result.dry_run_passed=$true
        $result.guard_category='passed'
    } catch {
        $message=$_.Exception.Message
        $result.guard_category = if($message -match 'heartbeat'){ 'stale_or_invalid_heartbeat' } elseif($message -match 'active|unmatched'){ 'active_or_unmatched_job' } elseif($message -match 'imminent|next_run'){ 'stale_or_imminent_next_run' } else { 'other_stop_guard' }
    }
} finally {
    $output=Join-Path $projectRoot ('artifacts/mereni/water_scheduler_stop_inspection_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
    [IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
}
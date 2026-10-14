param([Parameter(Mandatory=$true)][ValidateSet('RESTART_WATER_API')][string]$Confirm)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$principal=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if(-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Elevated API identity verification required.'}
function Get-ListenerPid([int]$port){
    $items=@(Get-NetTCPConnection -State Listen -LocalPort $port | Select-Object -ExpandProperty OwningProcess -Unique)
    if($items.Count -ne 1){throw 'Expected exactly one protected listener.'}
    return [int]$items[0]
}
$beforeDashboard=Get-ListenerPid 8001
$beforeCaddy=Get-ListenerPid 2019
$listener=Get-ListenerPid 8000
$processes=@(Get-CimInstance Win32_Process)
$leaf=$processes | Where-Object ProcessId -eq $listener
if(-not $leaf -or $leaf.Name -ne 'python.exe' -or $leaf.CommandLine -notmatch 'uvicorn.*services\.api\.main:app'){throw 'API leaf identity differs.'}
$chain=@($leaf)
for($i=0;$i -lt 3;$i++){
    $parent=$processes | Where-Object ProcessId -eq $chain[-1].ParentProcessId
    if(-not $parent -or $parent.Name -ne 'python.exe' -or -not $parent.CommandLine -or -not $parent.ExecutablePath){throw 'API parent identity unreadable.'}
    $chain+= $parent
}
if(@($chain).Count -ne 4){throw 'Expected one four-process API tree.'}
if($chain[1].CommandLine -notmatch 'uvicorn.*services\.api\.main:app' -or
   $chain[2].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+api' -or
   $chain[3].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+api' -or
   -not $chain[1].ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase) -or
   -not $chain[3].ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase)){
    throw 'API tree does not match reviewed launcher/interpreter structure.'
}
$ids=@($chain | ForEach-Object ProcessId)
if(@($processes | Where-Object {$_.ParentProcessId -in $ids -and $_.ProcessId -notin $ids -and $_.CreationDate -ge $chain[3].CreationDate}).Count){throw 'Unexpected child process; refuse API restart.'}
$result=[ordered]@{operation='restart_water_api';captured_at=[DateTime]::UtcNow.ToString('o');old_api_pids=$ids;stopped=$false;started=$false;live_verified=$false;dashboard_retained=$false;caddy_retained=$false;database_changed=$false}
try{
    foreach($item in $chain){
        $fresh=Get-CimInstance Win32_Process -Filter ('ProcessId='+$item.ProcessId)
        if(-not $fresh -or $fresh.CreationDate -ne $item.CreationDate -or $fresh.CommandLine -ne $item.CommandLine){throw 'API process changed during restart preparation.'}
    }
    foreach($item in $chain){
        if(Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue){
            Stop-Process -Id $item.ProcessId -Force -ErrorAction Stop
        }
    }
    Start-Sleep -Seconds 2
    if(@($ids | Where-Object {Get-Process -Id $_ -ErrorAction SilentlyContinue}).Count){throw 'Original API process remains.'}
    $result.stopped=$true
    $launcher=Join-Path $projectRoot 'start_api_dashboard.bat'
    Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',('""'+$launcher+'" api"')) -WorkingDirectory $projectRoot -WindowStyle Hidden
    $result.started=$true
    for($attempt=0;$attempt -lt 30;$attempt++){
        Start-Sleep -Seconds 1
        try{
            $api=Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health/live' -TimeoutSec 2
            $newApi=Get-ListenerPid 8000
            if($api.status -eq 'ok' -and $newApi -notin $ids){
                $result.live_verified=$true
                $result.new_api_pid=$newApi
                break
            }
        }catch{}
    }
    $result.dashboard_retained=(Get-ListenerPid 8001) -eq $beforeDashboard
    $result.caddy_retained=(Get-ListenerPid 2019) -eq $beforeCaddy
    if(-not($result.live_verified -and $result.dashboard_retained -and $result.caddy_retained)){throw 'API restart verification failed.'}
    $result.status='verified'
}finally{
    $result.completed_at=[DateTime]::UtcNow.ToString('o')
    $output=Join-Path $projectRoot ('artifacts/mereni/water_api_restart_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
    [IO.File]::WriteAllText($output,($result | ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
    $result | ConvertTo-Json -Depth 5
}

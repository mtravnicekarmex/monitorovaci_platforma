$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$principal=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if(-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Elevated inspection required.'}
$listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess -Unique)
if($listeners.Count -ne 1){throw 'Expected one API listener.'}
$processes=@(Get-CimInstance Win32_Process)
$api=$processes | Where-Object ProcessId -eq $listeners[0]
$identityReadable=!!($api.CommandLine -and $api.ExecutablePath)
$expectedIdentity=$identityReadable -and $api.CommandLine -match 'uvicorn.*services\.api\.main:app' -and $api.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase)
$parent=$processes | Where-Object ProcessId -eq $api.ParentProcessId
$grandparent=$processes | Where-Object ProcessId -eq $parent.ParentProcessId
$greatgrandparent=$processes | Where-Object ProcessId -eq $grandparent.ParentProcessId
$treeIds=@($api.ProcessId,$parent.ProcessId,$grandparent.ProcessId,$greatgrandparent.ProcessId)
$unexpected=@($processes | Where-Object {$_.ParentProcessId -in $treeIds -and $_.ProcessId -notin $treeIds})
$result=[ordered]@{operation='inspect_water_api_restart';captured_at=[DateTime]::UtcNow.ToString('o');listener_count=$listeners.Count;listener_pid=$listeners[0];identity_readable=$identityReadable;expected_identity=$expectedIdentity;command_matches_expected=$identityReadable -and $api.CommandLine -match 'uvicorn.*services\.api\.main:app';process_name=$api.Name;project_executable=$identityReadable -and $api.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase);parent_name=$parent.Name;parent_project_executable=!!($parent.ExecutablePath -and $parent.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase));parent_log_runner=!!($parent.CommandLine -match 'run_with_rotating_log\.py');parent_api_command=!!($parent.CommandLine -match 'uvicorn.*services\.api\.main:app');grandparent_name=$grandparent.Name;grandparent_project_executable=!!($grandparent.ExecutablePath -and $grandparent.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase));grandparent_log_runner=!!($grandparent.CommandLine -match 'run_with_rotating_log\.py');grandparent_expected_log_flag=!!($grandparent.CommandLine -match 'run_with_rotating_log\.py.*--log-name\s+api');greatgrandparent_name=$greatgrandparent.Name;greatgrandparent_project_executable=!!($greatgrandparent.ExecutablePath -and $greatgrandparent.ExecutablePath.StartsWith($projectRoot+'\',[StringComparison]::OrdinalIgnoreCase));greatgrandparent_log_runner=!!($greatgrandparent.CommandLine -match 'run_with_rotating_log\.py');greatgrandparent_expected_log_flag=!!($greatgrandparent.CommandLine -match 'run_with_rotating_log\.py.*--log-name\s+api');unexpected_child_count=$unexpected.Count;unexpected_child_names=@($unexpected | ForEach-Object Name);unexpected_child_parent_role=@($unexpected | ForEach-Object {if($_.ParentProcessId -eq $api.ProcessId){'leaf'}elseif($_.ParentProcessId -eq $parent.ProcessId){'parent'}elseif($_.ParentProcessId -eq $grandparent.ProcessId){'grandparent'}else{'greatgrandparent'}});database_changed=$false;process_changed=$false}
$output=Join-Path $projectRoot ('artifacts/mereni/water_api_restart_inspection_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.json')
[IO.File]::WriteAllText($output,($result | ConvertTo-Json),[Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json

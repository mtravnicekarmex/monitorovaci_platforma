param(
    [Parameter(Mandatory=$true)][ValidateSet('ACTIVATE_VODOMERY_REFERENCE')][string]$Confirm,
    [Parameter(Mandatory=$true)][string]$Preflight,
    [Parameter(Mandatory=$true)][string]$PreflightSha256
)
# Configuration-only approved operation. No scheduler/API start, import or DB write.
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$preflightPath=[IO.Path]::GetFullPath((Join-Path $projectRoot $Preflight))
$artifactRoot=[IO.Path]::GetFullPath((Join-Path $projectRoot 'artifacts'))+'\'
if(-not $preflightPath.StartsWith($artifactRoot,[StringComparison]::OrdinalIgnoreCase)){throw 'Preflight must be under artifacts.'}
if((Get-FileHash -LiteralPath $preflightPath -Algorithm SHA256).Hash -ne $PreflightSha256){throw 'Preflight hash differs.'}
$proof=Get-Content -LiteralPath $preflightPath -Raw -Encoding UTF8 | ConvertFrom-Json
if($proof.mode -ne 'read_only_activation_preflight' -or -not $proof.passed -or $proof.activation_enabled){throw 'Accepted inactive preflight required.'}
$age=[DateTimeOffset]::UtcNow-[DateTimeOffset]::Parse($proof.captured_at)
if($age.TotalMinutes -lt 0 -or $age.TotalMinutes -gt 30){throw 'Fresh activation preflight required.'}
foreach($scope in @('Process','User','Machine')){
    if([Environment]::GetEnvironmentVariable('VODOMERY_REFERENCE_ENABLED',$scope)){throw 'Environment override requires separate review.'}
}
# Existing elevated read-only helper verifies all Python identities twice and listeners.
& (Join-Path $PSScriptRoot 'verify_water_scheduler_absence.ps1')
$envPath=Join-Path $projectRoot '.env'
$original=[IO.File]::ReadAllBytes($envPath)
$utf8=[Text.UTF8Encoding]::new($false,$true)
$contents=$utf8.GetString($original)
$pattern='(?m)^[ \t]*VODOMERY_REFERENCE_ENABLED[ \t]*=[^\r\n]*'
$matches=[regex]::Matches($contents,$pattern)
if($matches.Count -gt 1){throw 'Duplicate activation key requires review.'}
if($matches.Count -eq 1){
    $updated=[regex]::Replace($contents,$pattern,'VODOMERY_REFERENCE_ENABLED=true')
}else{
    $newline=if($contents.Contains("`r`n")){"`r`n"}else{"`n"}
    $separator=if($contents.EndsWith("`n")){''}else{$newline}
    $updated=$contents+$separator+'VODOMERY_REFERENCE_ENABLED=true'+$newline
}
if($updated -eq $contents){throw 'Already activated; inspect runtime before retry.'}
$privateRoot=Join-Path $env:LOCALAPPDATA 'monitorovaci_platforma/recovery/gis_recovery_final_20261009'
if(-not (Test-Path -LiteralPath $privateRoot -PathType Container)){throw 'Established protected recovery directory missing.'}
$stamp=[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')
$backup=Join-Path $privateRoot ('water_activation_env_before_'+$stamp+'.backup')
$replaceBackup=Join-Path $privateRoot ('water_activation_env_replace_'+$stamp+'.backup')
$temporary=Join-Path $privateRoot ('water_activation_env_'+$stamp+'.tmp')
if((Test-Path -LiteralPath $backup) -or (Test-Path -LiteralPath $replaceBackup) -or (Test-Path -LiteralPath $temporary)){throw 'Private output already exists.'}
[IO.File]::WriteAllBytes($backup,$original)
$stage='backup_saved'
try{
    [IO.File]::WriteAllBytes($temporary,$utf8.GetBytes($updated))
    $stage='temporary_saved'
    if(-not [Linq.Enumerable]::SequenceEqual([byte[]][IO.File]::ReadAllBytes($envPath),[byte[]]$original)){throw 'Env changed during preparation.'}
    $stage='env_original_rechecked'
    [IO.File]::Replace($temporary,$envPath,$replaceBackup)
    $stage='env_replaced'
    $result=[ordered]@{operation='activate_vodomery_reference';captured_at=[DateTime]::UtcNow.ToString('o');activation_enabled=$true;only_activation_key_changed=$true;private_env_backup_created=$true;database_changed=$false;scheduler_started=$false;api_restarted=$false}
    $output=Join-Path $projectRoot ('artifacts/mereni/vodomery_reference_activation_'+$stamp+'.json')
    [IO.File]::WriteAllText($output,($result | ConvertTo-Json),$utf8)
    $stage='result_written'
    $result | ConvertTo-Json
}catch{
    $inner=$_.Exception.InnerException
    $failure=[pscustomobject]@{operation='activate_vodomery_reference';failed_after=$stage;exception_type=$_.Exception.GetType().Name;hresult=$_.Exception.HResult;inner_type=if($inner){$inner.GetType().Name}else{$null};inner_hresult=if($inner){$inner.HResult}else{$null}}
    $failurePath=Join-Path $projectRoot ('artifacts/mereni/vodomery_reference_activation_failure_'+$stamp+'.json')
    [IO.File]::WriteAllText($failurePath,($failure | ConvertTo-Json),$utf8)
    $failure | ConvertTo-Json
    throw 'Activation helper failed; inspect bounded stage and current flag before retry.'
}finally{
    if(Test-Path -LiteralPath $temporary){Remove-Item -LiteralPath $temporary}
}

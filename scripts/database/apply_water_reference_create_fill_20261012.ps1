# Executes only the explicitly approved create-fill batch and its reviewed gates.
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if(-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Elevation required for live scheduler absence verification.'}
$python=Join-Path $projectRoot '.venv/Scripts/python.exe'
$runner=Join-Path $PSScriptRoot 'migrate_vodomery_reference.py'
$plan=Join-Path $projectRoot 'artifacts/mereni/vodomery_reference_preflight_after_backup_20261012.json'
$stopEvidence=Join-Path $projectRoot 'artifacts/mereni/water_scheduler_already_absent_20261012_123754_725.json'
$backupManifest=Join-Path $env:LOCALAPPDATA 'monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261012_123935.manifest.json'
$output=Join-Path $projectRoot 'artifacts/mereni/vodomery_reference_create_fill_approved_20261012.json'
$log=Join-Path $projectRoot 'artifacts/mereni/vodomery_reference_create_fill_approved_20261012.jsonl'
if((Test-Path -LiteralPath $output) -or (Test-Path -LiteralPath $log)){throw 'Apply artifacts already exist; verify result before any retry.'}
& $python $runner create-fill --confirm CREATE_FILL_VODOMERY_REFERENCE --plan $plan `
    --plan-sha256 48879007fcfead5f8ea3bdae1c791f696889bf712cb643fe7078d681ef2546e8 `
    --stop-evidence $stopEvidence --backup-manifest $backupManifest --output $output |
    ForEach-Object {[IO.File]::AppendAllText($log,([string]$_+[Environment]::NewLine),[Text.UTF8Encoding]::new($false))}
if($LASTEXITCODE -ne 0){throw 'Create-fill refused or failed; inspect bounded journal and live DB before retry.'}

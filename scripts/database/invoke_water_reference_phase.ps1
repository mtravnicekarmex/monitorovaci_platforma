param(
    [Parameter(Mandatory=$true)][ValidateSet('add-fk','validate-fk','drop-old-fk','restore-old-fk','remove-new-fk')][string]$Action,
    [Parameter(Mandatory=$true)][ValidateSet('Mereni_vodomery_vse','vodomery_anomaly_profiles','vodomery_anomaly_events','vodomery_expected_zero','vodomery_alert_rules')][string]$Table,
    [Parameter(Mandatory=$true)][string]$Confirm,
    [Parameter(Mandatory=$true)][string]$Output
)
# One specifically approved phase/table per invocation. No activation or restart.
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if(-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Elevation required for complete scheduler absence verification.'}
$outputPath=[IO.Path]::GetFullPath((Join-Path $projectRoot $Output))
$artifactRoot=[IO.Path]::GetFullPath((Join-Path $projectRoot 'artifacts'))+'\'
if(-not $outputPath.StartsWith($artifactRoot,[StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetExtension($outputPath) -ne '.json'){throw 'JSON output must stay under artifacts.'}
$log=[IO.Path]::ChangeExtension($outputPath,'.jsonl')
if((Test-Path -LiteralPath $outputPath) -or (Test-Path -LiteralPath $log)){throw 'Phase artifacts exist; inspect live result before retry.'}
$python=Join-Path $projectRoot '.venv/Scripts/python.exe'
$runner=Join-Path $PSScriptRoot 'migrate_vodomery_reference.py'
$plan=Join-Path $projectRoot 'artifacts/mereni/vodomery_reference_preflight_after_backup_20261012.json'
$stopEvidence=Join-Path $projectRoot 'artifacts/mereni/water_scheduler_already_absent_20261012_123754_725.json'
$backupManifest=Join-Path $env:LOCALAPPDATA 'monitorovaci_platforma/recovery/gis_recovery_final_20261009/production_before_gis_20261012_123935.manifest.json'
& $python $runner $Action --table $Table --confirm $Confirm --plan $plan `
    --plan-sha256 48879007fcfead5f8ea3bdae1c791f696889bf712cb643fe7078d681ef2546e8 `
    --stop-evidence $stopEvidence --backup-manifest $backupManifest --output $outputPath |
    ForEach-Object {[IO.File]::AppendAllText($log,([string]$_+[Environment]::NewLine),[Text.UTF8Encoding]::new($false))}
if($LASTEXITCODE -ne 0){throw 'Phase refused or failed; inspect bounded journal and live DB before retry.'}

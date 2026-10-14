param([Parameter(Mandatory=$true)][string]$Evidence)
# Runs only the separately approved read-only production dump in elevated context.
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$identity=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Elevation required for live absence validation.' }
$python=Join-Path $projectRoot '.venv/Scripts/python.exe'
$backup=Join-Path $PSScriptRoot 'backup_gis_production.py'
$output=Join-Path $projectRoot ('artifacts/mereni/water_reference_backup_'+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff')+'.jsonl')
if(Test-Path -LiteralPath $output){throw 'Backup output already exists.'}
& $python $backup backup --stop-evidence $Evidence --confirm BACKUP_PGDATABASE |
    ForEach-Object { [IO.File]::AppendAllText($output,([string]$_+[Environment]::NewLine),[Text.UTF8Encoding]::new($false)) }
if($LASTEXITCODE -ne 0){throw 'Production backup or full verification failed.'}

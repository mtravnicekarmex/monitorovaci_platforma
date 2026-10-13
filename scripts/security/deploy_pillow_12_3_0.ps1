param([switch]$Apply, [string]$Confirm)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$candidate = Join-Path $root 'artifacts/security/pillow_12_3_0_candidate'
$backup = Join-Path $candidate 'rollback_baseline'
$python = Join-Path $root '.venv-production/Scripts/python.exe'
$wheelNew = Join-Path $candidate 'wheels/pillow-12.3.0-cp314-cp314-win_amd64.whl'
$wheelOld = Join-Path $candidate 'wheels/pillow-12.2.0-cp314-cp314-win_amd64.whl'
$manifestNames = @('requirements-production.in', 'requirements-production.lock.txt')
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Elevated process identity verification required.' }
if ($Apply -and $Confirm -cne 'DEPLOY_PILLOW_12_3_0') { throw 'Invalid deployment confirmation.' }

function Get-ListenerPid([int]$port) {
    $ids = @(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($ids.Count -ne 1) { throw "Expected exactly one listener on port $port." }
    return [int]$ids[0]
}
function Assert-Hash([string]$path, [string]$expected) {
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -cne $expected) { throw "Artifact hash mismatch: $(Split-Path $path -Leaf)" }
}
function Assert-Environment {
    & $python (Join-Path $root 'scripts/verify_production_environment.py') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production lock verification failed.' }
    & $python -m pip check | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production pip check failed.' }
}
function Assert-PillowSmoke([string]$expectedVersion) {
    & $python (Join-Path $candidate 'candidate_smoke.py') $expectedVersion | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Pillow integration smoke failed for $expectedVersion." }
}
function Install-Wheel([string]$path) {
    & $python -m pip install --no-index --no-deps --force-reinstall $path | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Offline wheel installation failed: $(Split-Path $path -Leaf)" }
}
function Test-Dashboard([int[]]$oldIds) {
    for ($n = 0; $n -lt 45; $n++) {
        Start-Sleep -Seconds 1
        try {
            $health = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8001/_stcore/health' -TimeoutSec 2
            $newPid = Get-ListenerPid 8001
            if ($health.StatusCode -eq 200 -and $newPid -notin $oldIds) { return $newPid }
        } catch { }
    }
    throw 'Dashboard did not become healthy with a new process.'
}
function Start-Dashboard {
    $launcher = Join-Path $root 'start_api_dashboard.bat'
    Start-Process -FilePath $env:ComSpec -ArgumentList @('/d', '/c', ('""' + $launcher + '" dashboard"')) -WorkingDirectory $root -WindowStyle Hidden
}

$report = [ordered]@{ operation = 'deploy_pillow_12_3_0'; captured_at = [DateTime]::UtcNow.ToString('o'); mode = $(if ($Apply) { 'apply' } else { 'dry_run' }); status = 'preflight'; stopped = $false; installed = $false; restarted = $false; rollback_attempted = $false; rollback_verified = $false }
$output = Join-Path $candidate ('deployment_' + [DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff') + '.json')
$oldIds = @()
$apiPid = 0
$caddyPid = 0
try {
    Assert-Hash $wheelOld '4E6C62E9D237E9B65FAC06857D511E90D8461A32ADCC1B9065EA0C0FA3A28150'
    Assert-Hash $wheelNew 'FDAFC9CCE40277E0F7A0FEABCE0EE50DD2FA1800F3B38015E51296B5E814048D'
    foreach ($name in $manifestNames) {
        $active = Join-Path $root $name
        $saved = Join-Path $backup $name
        $proposed = if ($name -eq 'requirements-production.in') {
            Join-Path $candidate 'requirements-production.in.candidate.txt'
        } else {
            Join-Path $candidate 'requirements-production.lock.candidate.txt'
        }
        if ((Get-FileHash $active).Hash -cne (Get-FileHash $saved).Hash) { throw "Active manifest changed: $name" }
        $oldText = [IO.File]::ReadAllText($active)
        $newText = [IO.File]::ReadAllText($proposed)
        $oldPin = if ($name -eq 'requirements-production.in') { 'Pillow==12.2.0' } else { 'pillow==12.2.0' }
        $newPin = if ($name -eq 'requirements-production.in') { 'Pillow==12.3.0' } else { 'pillow==12.3.0' }
        if ($oldText.Replace($oldPin, $newPin) -cne $newText) { throw "Candidate manifest differs beyond Pillow: $name" }
    }
    if (-not (Test-Path (Join-Path $backup 'PIL')) -or -not (Test-Path (Join-Path $backup 'pillow-12.2.0.dist-info'))) { throw 'Rollback package is incomplete.' }
    if (-not (Test-Path (Join-Path $root '.venv-production/Lib/site-packages/pillow-12.2.0.dist-info'))) { throw 'Expected installed Pillow 12.2.0 is absent.' }
    Assert-Environment
    Assert-PillowSmoke '12.2.0'
    $apiPid = Get-ListenerPid 8000
    $dashboardPid = Get-ListenerPid 8001
    $caddyPid = Get-ListenerPid 2019
    if ((Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health/live' -TimeoutSec 3).status -ne 'ok') { throw 'API preflight health failed.' }
    if ((Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8001/_stcore/health' -TimeoutSec 3).StatusCode -ne 200) { throw 'Dashboard preflight health failed.' }
    $metrics = Get-Content (Join-Path $root 'core/scheduler/logs/scheduler_metrics.json') -Raw | ConvertFrom-Json
    if (-not $metrics.scheduler_running -or -not $metrics.last_heartbeat) { throw 'Scheduler preflight failed.' }
    $heartbeatAge = (Get-Date) - [datetime]::Parse($metrics.last_heartbeat)
    if ($heartbeatAge.TotalSeconds -lt 0 -or $heartbeatAge.TotalSeconds -gt 600) { throw 'Scheduler heartbeat is stale or invalid.' }
    foreach ($job in $metrics.jobs.PSObject.Properties) {
        if ($job.Value.last_status -eq 'running' -or
            ($job.Value.last_started -and (-not $job.Value.last_completed -or
            [datetime]::Parse($job.Value.last_started) -gt [datetime]::Parse($job.Value.last_completed)))) {
            throw 'A scheduler job appears active.'
        }
    }
    $processes = @(Get-CimInstance Win32_Process)
    $leaf = $processes | Where-Object ProcessId -eq $dashboardPid
    if (-not $leaf -or $leaf.Name -ne 'python.exe' -or $leaf.CommandLine -notmatch 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login.py') { throw 'Dashboard listener identity differs.' }
    $chain = @($leaf)
    for ($i = 0; $i -lt 3; $i++) {
        $parent = $processes | Where-Object ProcessId -eq $chain[-1].ParentProcessId
        if (-not $parent -or $parent.Name -ne 'python.exe' -or -not $parent.CommandLine -or -not $parent.ExecutablePath) { throw 'Dashboard parent identity unreadable.' }
        $chain += $parent
    }
    $prefix = $root + '\'
    if ($chain[1].CommandLine -notmatch 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login.py' -or
        $chain[2].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+dashboard' -or
        $chain[3].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+dashboard' -or
        -not $chain[1].ExecutablePath.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase) -or
        -not $chain[3].ExecutablePath.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Dashboard tree does not match launcher.' }
    $oldIds = @($chain | ForEach-Object ProcessId)
    if (@($processes | Where-Object { $_.ParentProcessId -in $oldIds -and $_.ProcessId -notin $oldIds -and $_.CreationDate -ge $chain[3].CreationDate }).Count) { throw 'Unexpected dashboard child process.' }
    $venvPrefix = Join-Path $root '.venv-production'
    $pilPrefix = Join-Path $root '.venv-production/Lib/site-packages/PIL'
    $otherPython = @($processes | Where-Object {
        $_.Name -eq 'python.exe' -and $_.ProcessId -notin $oldIds -and
        $_.ExecutablePath -and $_.ExecutablePath.StartsWith($venvPrefix + '\', [StringComparison]::OrdinalIgnoreCase)
    })
    foreach ($item in $otherPython) {
        $modules = @(Get-Process -Id $item.ProcessId -Module -ErrorAction Stop)
        if (@($modules | Where-Object {
            $_.FileName -and $_.FileName.StartsWith($pilPrefix + '\', [StringComparison]::OrdinalIgnoreCase)
        }).Count) { throw 'Pillow native module is loaded outside dashboard; refuse dashboard-only update.' }
    }
    $report.other_production_python_count = $otherPython.Count
    $report.old_dashboard_pids = $oldIds
    $report.api_pid = $apiPid
    $report.caddy_pid = $caddyPid
    if (-not $Apply) { $report.status = 'ready'; return }
    foreach ($item in $chain) {
        $fresh = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $item.ProcessId)
        if (-not $fresh -or $fresh.CreationDate -ne $item.CreationDate -or $fresh.CommandLine -ne $item.CommandLine) { throw 'Dashboard process changed during preflight.' }
    }
    foreach ($item in $chain) { if (Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue) { Stop-Process -Id $item.ProcessId -Force -ErrorAction Stop } }
    $report.stopped = $true
    Start-Sleep -Seconds 2
    if (Get-NetTCPConnection -State Listen -LocalPort 8001 -ErrorAction SilentlyContinue) { throw 'Dashboard listener remains after stop.' }
    Install-Wheel $wheelNew
    $report.installed = $true
    Copy-Item (Join-Path $candidate 'requirements-production.in.candidate.txt') (Join-Path $root 'requirements-production.in') -Force
    Copy-Item (Join-Path $candidate 'requirements-production.lock.candidate.txt') (Join-Path $root 'requirements-production.lock.txt') -Force
    Assert-Environment
    Assert-PillowSmoke '12.3.0'
    Start-Dashboard
    $report.new_dashboard_pid = Test-Dashboard $oldIds
    $report.restarted = $true
    if ((Get-ListenerPid 8000) -ne $apiPid -or (Get-ListenerPid 2019) -ne $caddyPid) { throw 'Protected listener changed during deployment.' }
    if ((Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health/live' -TimeoutSec 3).status -ne 'ok') { throw 'API health failed after deployment.' }
    $report.status = 'verified'
} catch {
    $report.status = 'failed'
    $report.error = $_.Exception.Message
    if ($Apply -and $report.stopped) {
        $report.rollback_attempted = $true
        try {
            $currentListener = @(Get-NetTCPConnection -State Listen -LocalPort 8001 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique)
            if ($currentListener.Count) {
                if ($currentListener.Count -ne 1 -or $currentListener[0] -in $oldIds) { throw 'Unrecognized dashboard listener during rollback.' }
                $currentProcesses = @(Get-CimInstance Win32_Process)
                $currentLeaf = $currentProcesses | Where-Object ProcessId -eq $currentListener[0]
                if (-not $currentLeaf -or $currentLeaf.Name -ne 'python.exe' -or $currentLeaf.CommandLine -notmatch 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login.py') { throw 'New dashboard identity unreadable during rollback.' }
                $currentChain = @($currentLeaf)
                for ($i = 0; $i -lt 3; $i++) {
                    $parent = $currentProcesses | Where-Object ProcessId -eq $currentChain[-1].ParentProcessId
                    if (-not $parent -or $parent.Name -ne 'python.exe' -or -not $parent.ExecutablePath.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'New dashboard parent identity unreadable during rollback.' }
                    $currentChain += $parent
                }
                if ($currentChain[1].CommandLine -notmatch 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login.py' -or
                    $currentChain[2].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+dashboard' -or
                    $currentChain[3].CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+dashboard') { throw 'New dashboard tree differs during rollback.' }
                foreach ($item in $currentChain) { if (Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue) { Stop-Process -Id $item.ProcessId -Force -ErrorAction Stop } }
            }
            foreach ($name in $manifestNames) { Copy-Item (Join-Path $backup $name) (Join-Path $root $name) -Force }
            Install-Wheel $wheelOld
            Assert-Environment
            Assert-PillowSmoke '12.2.0'
            Start-Dashboard
            $report.rollback_dashboard_pid = Test-Dashboard $oldIds
            $report.rollback_verified = $true
            $report.status = 'rolled_back'
        } catch { $report.rollback_error = $_.Exception.Message }
    }
} finally {
    $report.completed_at = [DateTime]::UtcNow.ToString('o')
    [IO.File]::WriteAllText($output, ($report | ConvertTo-Json -Depth 5), [Text.UTF8Encoding]::new($false))
    $report | ConvertTo-Json -Depth 5
}

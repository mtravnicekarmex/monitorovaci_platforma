param([switch]$Apply, [string]$Confirm)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$candidate = Join-Path $root 'artifacts/security/soupsieve_2_9_1_candidate'
$backup = Join-Path $candidate 'rollback_baseline'
$python = Join-Path $root '.venv-production/Scripts/python.exe'
$venvConfig = Join-Path $root '.venv-production/pyvenv.cfg'
$baseExeLines = @(Get-Content -LiteralPath $venvConfig -Encoding UTF8 | Where-Object { $_ -match '^executable\s*=\s*(.+)$' })
if ($baseExeLines.Count -ne 1) { throw 'Production venv base interpreter is not uniquely declared.' }
$basePython = ([regex]::Match($baseExeLines[0], '^executable\s*=\s*(.+)$')).Groups[1].Value.Trim()
if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath $basePython) -or
    -not [string]::Equals([IO.Path]::GetFileName($basePython), 'python.exe', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Production launcher or base interpreter is missing.'
}
$lock = Join-Path $root 'requirements-production.lock.txt'
$oldWheel = Join-Path $candidate 'wheels/soupsieve-2.8.4-py3-none-any.whl'
$newWheel = Join-Path $candidate 'wheels/soupsieve-2.9.1-py3-none-any.whl'
$patterns = [ordered]@{
    scheduler = '(?:^|[\s"\\/])main\.py(?:[\s"]|$)'
    api = 'services\.api\.main:app|--log-name\s+api(?:\s|$)'
    dashboard = 'streamlit.*moduly[\\/]apps[\\/]dashboard[\\/]login\.py|--log-name\s+dashboard(?:\s|$)'
}
$expectedCounts = @{scheduler=2; api=4; dashboard=4}
$identity = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Elevated Windows session required.' }
if ($Apply -and $Confirm -cne 'DEPLOY_SOUPSIEVE_2_9_1') { throw 'Invalid deployment confirmation.' }

function Assert-FileHash([string]$path, [string]$expected) {
    if (-not (Test-Path -LiteralPath $path) -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -cne $expected) {
        throw "Missing or changed candidate artifact: $(Split-Path $path -Leaf)"
    }
}
function Assert-Environment {
    & $python (Join-Path $root 'scripts/verify_production_environment.py') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production lock verification failed.' }
    & $python -m pip check | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production pip check failed.' }
}
function Assert-Version([string]$expected) {
    & $python -c 'import soupsieve, importlib.metadata, sys; assert importlib.metadata.version(sys.argv[2]) == sys.argv[1]' $expected 'soupsieve'
    if ($LASTEXITCODE -ne 0) { throw "soupsieve version $expected not verified." }
}
function Assert-Health([string]$kind) {
    $url = if ($kind -eq 'api') { 'http://127.0.0.1:8000/health/live' } else { 'http://127.0.0.1:8001/_stcore/health' }
    $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 3
    if ($response.StatusCode -ne 200) { throw "$kind health failed." }
    if ($kind -eq 'api' -and (($response.Content | ConvertFrom-Json).status -ne 'ok')) { throw 'API health payload failed.' }
}
function Assert-SchedulerIdle {
    $metrics = Get-Content -LiteralPath (Join-Path $root 'core/scheduler/logs/scheduler_metrics.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $age = ((Get-Date) - [datetime]$metrics.last_heartbeat).TotalSeconds
    if (-not $metrics.scheduler_running -or $age -lt -5 -or $age -gt 330) { throw 'Fresh scheduler heartbeat required.' }
    foreach ($job in $metrics.jobs.PSObject.Properties) {
        if ($job.Value.last_status -eq 'running' -or ($job.Value.last_started -and
            (-not $job.Value.last_completed -or [datetime]$job.Value.last_started -gt [datetime]$job.Value.last_completed))) {
            throw 'Scheduler job is active or has an unmatched start.'
        }
    }
    $schedule = Get-Content -LiteralPath (Join-Path $root 'core/scheduler/job_schedule.py') -Raw -Encoding UTF8
    $ids = @([regex]::Matches($schedule, 'id\s*=\s*"([^"]+)"') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique)
    if (-not $ids.Count -or 'quarter_hour_job' -notin $ids) { throw 'Registered scheduler jobs unreadable.' }
    foreach ($id in $ids) {
        $entry = $metrics.jobs.PSObject.Properties[$id]
        if (-not $entry -or -not $entry.Value.next_run -or
            ([DateTimeOffset]::Parse([string]$entry.Value.next_run) - [DateTimeOffset]::Now).TotalSeconds -lt 180) {
            throw "Job $id is imminent or has stale next-run metadata."
        }
    }
    return $metrics
}
function Get-AppTrees([switch]$AllowMissing) {
    $processes = @(Get-CimInstance Win32_Process)
    $pythonProcesses = @($processes | Where-Object { $_.Name -match '^pythonw?\.exe$' })
    if (@($pythonProcesses | Where-Object { -not $_.CommandLine -or -not $_.ExecutablePath }).Count) { throw 'Python process identities unreadable.' }
    $trees = [ordered]@{}
    foreach ($kind in $patterns.Keys) {
        $matches = @($pythonProcesses | Where-Object {
            $_.CommandLine -match $patterns[$kind] -and
            [string]::Equals($_.ExecutablePath, $python, [StringComparison]::OrdinalIgnoreCase)
        })
        $matchIds = @($matches | ForEach-Object ProcessId)
        $roots = @($matches | Where-Object {
            $parentId = $_.ParentProcessId
            $hasAncestor = $false
            for ($depth=0; $depth -lt 24 -and $parentId; $depth++) {
                if ($parentId -in $matchIds) { $hasAncestor = $true; break }
                $ancestor = $processes | Where-Object ProcessId -eq $parentId | Select-Object -First 1
                if (-not $ancestor) { break }
                $parentId = $ancestor.ParentProcessId
            }
            -not $hasAncestor
        })
        if ($AllowMissing -and -not $roots.Count) { $trees[$kind] = @(); continue }
        if ($roots.Count -ne 1) { throw "Expected exactly one $kind process tree." }
        $tree = @($roots[0])
        for ($generation=0; $generation -lt 16; $generation++) {
            $treeIds = @($tree | ForEach-Object ProcessId)
            $children = @($processes | Where-Object { $_.ParentProcessId -in $treeIds -and $_.ProcessId -notin $treeIds })
            if (-not $children.Count) { break }
            $tree += $children
        }
        $unexpected = @($tree | Where-Object { $_.Name -ne 'python.exe' -or
            -not $_.ExecutablePath -or -not $_.CommandLine -or
            -not ([string]::Equals($_.ExecutablePath, $python, [StringComparison]::OrdinalIgnoreCase) -or
                [string]::Equals($_.ExecutablePath, $basePython, [StringComparison]::OrdinalIgnoreCase)) -or
            $_.CommandLine -notmatch $patterns[$kind] })
        if ($unexpected.Count) {
            # Only process identity fields are reported; never expose command lines or paths.
            $identities = @($unexpected | ForEach-Object {
                '{0} (pid={1}, parent={2})' -f $_.Name, $_.ProcessId, $_.ParentProcessId
            })
            throw "Unexpected child in $kind process tree: $($identities -join ', ')."
        }
        if (-not $AllowMissing -and $tree.Count -ne $expectedCounts[$kind]) { throw "Unexpected $kind process count." }
        if (-not $AllowMissing -and (
            @($tree | Where-Object { [string]::Equals($_.ExecutablePath, $python, [StringComparison]::OrdinalIgnoreCase) }).Count -ne ($expectedCounts[$kind] / 2) -or
            @($tree | Where-Object { [string]::Equals($_.ExecutablePath, $basePython, [StringComparison]::OrdinalIgnoreCase) }).Count -ne ($expectedCounts[$kind] / 2))) {
            throw "Unexpected launcher/interpreter pairing in $kind process tree."
        }
        $trees[$kind] = $tree
    }
    $allIds = @($trees.Values | ForEach-Object { $_ } | ForEach-Object ProcessId)
    if (@($allIds | Select-Object -Unique).Count -ne $allIds.Count) { throw 'Overlapping application trees.' }
    # Caddy is deliberately retained. Its log runner also uses the production
    # Python venv, so identify that exact wrapper pair before checking for
    # other production Python processes.
    $caddyOwners = @(Get-NetTCPConnection -State Listen -LocalPort 2019 -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique)
    if ($caddyOwners.Count -ne 1) { throw 'Expected one Caddy listener.' }
    $caddy = $processes | Where-Object ProcessId -eq $caddyOwners[0] | Select-Object -First 1
    $caddyBase = $processes | Where-Object ProcessId -eq $caddy.ParentProcessId | Select-Object -First 1
    $caddyLauncher = $processes | Where-Object ProcessId -eq $caddyBase.ParentProcessId | Select-Object -First 1
    $caddyPattern = 'run_with_rotating_log\.py.*--log-name\s+caddy'
    if (-not $caddy -or $caddy.Name -ne 'caddy.exe' -or
        -not [string]::Equals($caddy.ExecutablePath, 'C:\Program Files\Caddy\caddy.exe', [StringComparison]::OrdinalIgnoreCase) -or
        -not $caddyBase -or $caddyBase.Name -ne 'python.exe' -or
        -not [string]::Equals($caddyBase.ExecutablePath, $basePython, [StringComparison]::OrdinalIgnoreCase) -or
        $caddyBase.CommandLine -notmatch $caddyPattern -or
        -not $caddyLauncher -or $caddyLauncher.Name -ne 'python.exe' -or
        -not [string]::Equals($caddyLauncher.ExecutablePath, $python, [StringComparison]::OrdinalIgnoreCase) -or
        $caddyLauncher.CommandLine -notmatch $caddyPattern) {
        throw 'Caddy and its retained production Python wrapper differ from the reviewed launcher.'
    }
    $protectedCaddyIds = @($caddyBase.ProcessId, $caddyLauncher.ProcessId)
    $otherProduction = @($pythonProcesses | Where-Object {
        $_.ExecutablePath.StartsWith((Join-Path $root '.venv-production') + '\', [StringComparison]::OrdinalIgnoreCase) -and
        $_.ProcessId -notin $allIds -and $_.ProcessId -notin $protectedCaddyIds
    })
    if ($otherProduction.Count) {
        $identities = @($otherProduction | ForEach-Object {
            '{0} (pid={1}, parent={2})' -f $_.Name, $_.ProcessId, $_.ParentProcessId
        })
        throw "Unrecognized production Python process: $($identities -join ', ')."
    }
    return $trees
}
function Assert-Listener([int]$port, [object[]]$tree) {
    $owners = @(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($owners.Count -ne 1 -or ($tree -and $owners[0] -notin @($tree | ForEach-Object ProcessId))) { throw "Unexpected listener on port $port." }
    return [int]$owners[0]
}
function Stop-Trees($trees) {
    foreach ($kind in @('scheduler','dashboard','api')) {
        foreach ($item in $trees[$kind]) {
            $fresh = Get-CimInstance Win32_Process -Filter "ProcessId=$($item.ProcessId)"
            if (-not $fresh) { continue }
            if ($fresh.CreationDate -ne $item.CreationDate -or $fresh.CommandLine -ne $item.CommandLine -or $fresh.ExecutablePath -ne $item.ExecutablePath) {
                throw 'Application process changed during stop; stale PID refused.'
            }
            Stop-Process -Id $item.ProcessId -Force -ErrorAction Stop
        }
    }
    Start-Sleep -Seconds 2
    foreach ($item in @($trees.Values | ForEach-Object { $_ })) {
        if (Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue) { throw 'Captured process remains after stop.' }
    }
    if (Get-NetTCPConnection -State Listen -LocalPort 8000,8001 -ErrorAction SilentlyContinue) { throw 'API/dashboard listener remains after stop.' }
}
function Start-App([string]$kind) {
    $launcher = Join-Path $root 'start_api_dashboard.bat'
    Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',('""' + $launcher + '" ' + $kind + '"')) -WorkingDirectory $root -WindowStyle Hidden
}
function Wait-Health([string]$kind, [int[]]$oldIds) {
    $port = if ($kind -eq 'api') { 8000 } else { 8001 }
    for ($attempt=0; $attempt -lt 45; $attempt++) {
        Start-Sleep -Seconds 1
        try {
            Assert-Health $kind
            $listenerPid = Assert-Listener $port @()
            if ($listenerPid -notin $oldIds) { return $listenerPid }
        } catch { }
    }
    throw "$kind did not become healthy with a new process."
}
function Wait-Scheduler([datetime]$since, [int[]]$oldIds) {
    for ($attempt=0; $attempt -lt 25; $attempt++) {
        Start-Sleep -Seconds 1
        $metrics = Get-Content -LiteralPath (Join-Path $root 'core/scheduler/logs/scheduler_metrics.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($metrics.scheduler_running -and $metrics.last_heartbeat -and [datetime]$metrics.last_heartbeat -ge $since) {
            try {
                $trees = Get-AppTrees
                if (@($trees.scheduler | ForEach-Object ProcessId | Where-Object { $_ -in $oldIds }).Count -eq 0) { return @($trees.scheduler | ForEach-Object ProcessId) }
            } catch { }
        }
    }
    throw 'Scheduler did not produce a fresh heartbeat with a new process tree.'
}
function Install-Wheel([string]$wheel) {
    & $python -m pip install --no-index --no-deps --force-reinstall $wheel | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Offline wheel installation failed: $(Split-Path $wheel -Leaf)" }
}
function Start-And-Verify([int[]]$oldIds, [int]$caddyPid, [string]$expectedVersion) {
    Start-App 'api'
    $newApi = Wait-Health 'api' $oldIds
    & $python (Join-Path $candidate 'candidate_smoke.py') $expectedVersion | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Post-install Beautiful Soup/Soup Sieve smoke failed.' }
    Start-App 'dashboard'
    $newDashboard = Wait-Health 'dashboard' $oldIds
    $startTime = Get-Date
    Start-App 'scheduler'
    $newScheduler = Wait-Scheduler $startTime $oldIds
    if ((Assert-Listener 2019 @()) -ne $caddyPid) { throw 'Caddy listener changed.' }
    return @{api=$newApi;dashboard=$newDashboard;scheduler=$newScheduler}
}

$report = [ordered]@{operation='deploy_soupsieve_2_9_1'; captured_at=[DateTime]::UtcNow.ToString('o');
    mode=if($Apply){'apply'}else{'dry_run'}; status='preflight'; stopped=$false; installed=$false;
    restarted=$false; rollback_attempted=$false; rollback_verified=$false }
$output = Join-Path $candidate ('deployment_' + [DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff') + '.json')
try {
    $task = Get-ScheduledTask -TaskName 'API_dashboard_caddy'
    if ([string]$task.State -ne 'Ready' -or -not $task.Settings.Enabled -or
        @($task.Triggers).Count -ne 1 -or $task.Triggers[0].CimClass.CimClassName -ne 'MSFT_TaskBootTrigger' -or
        -not @($task.Actions | Where-Object { $_.Arguments -match 'start_api_dashboard\.bat' -or $_.Execute -match 'start_api_dashboard\.bat' }).Count) {
        throw 'Startup task differs from the reviewed enabled boot task.'
    }
    Assert-FileHash $oldWheel 'E7E6B0769C8F51ED59ACAB6E994B00621096CFB1C640A7509295987388FBAF65'
    Assert-FileHash $newWheel '4F4477399246B7A0C720A88CA2454B11CD6BB9AE4C9D170140786E916776C14C'
    foreach ($name in @('requirements-production.in','requirements-production.lock.txt')) {
        $active = Join-Path $root $name
        $saved = Join-Path $backup $name
        if ((Get-FileHash $active).Hash -cne (Get-FileHash $saved).Hash) { throw "Active manifest changed: $name" }
    }
    if ([IO.File]::ReadAllText((Join-Path $candidate 'requirements-production.in.candidate.txt')) -cne
        [IO.File]::ReadAllText((Join-Path $root 'requirements-production.in'))) { throw 'Direct manifest candidate changed.' }
    $beforeText = [IO.File]::ReadAllText($lock)
    $afterText = [IO.File]::ReadAllText((Join-Path $candidate 'requirements-production.lock.candidate.txt'))
    if ($beforeText.Replace('soupsieve==2.8.4','soupsieve==2.9.1') -cne $afterText) { throw 'Candidate lock differs beyond soupsieve.' }
    if (-not (Test-Path (Join-Path $backup 'soupsieve')) -or -not (Test-Path (Join-Path $backup 'soupsieve-2.8.4.dist-info')) -or
        -not (Test-Path (Join-Path $root '.venv-production/Lib/site-packages/soupsieve-2.8.4.dist-info'))) { throw 'Rollback package incomplete.' }
    Assert-Environment
    Assert-Version '2.8.4'
    $metrics = Assert-SchedulerIdle
    Assert-Health 'api'; Assert-Health 'dashboard'
    $trees = Get-AppTrees
    $apiPid = Assert-Listener 8000 $trees.api
    $dashboardPid = Assert-Listener 8001 $trees.dashboard
    $caddyPid = Assert-Listener 2019 @()
    $oldIds = @($trees.Values | ForEach-Object { $_ } | ForEach-Object ProcessId)
    $report.old_process_pids = $oldIds
    $report.api_pid = $apiPid; $report.dashboard_pid = $dashboardPid; $report.caddy_pid = $caddyPid
    $report.next_quarter_hour_job = $metrics.jobs.quarter_hour_job.next_run
    if (-not $Apply) { $report.status = 'ready'; return }
    [void](Assert-SchedulerIdle)
    $report.stopped = $true
    Stop-Trees $trees
    Install-Wheel $newWheel
    $report.installed = $true
    Copy-Item -LiteralPath (Join-Path $candidate 'requirements-production.lock.candidate.txt') -Destination $lock -Force
    Assert-Environment
    Assert-Version '2.9.1'
    $new = Start-And-Verify $oldIds $caddyPid '2.9.1'
    $report.new_process_pids = $new
    $report.restarted = $true
    $report.status = 'verified'
} catch {
    $report.status = 'failed'
    $report.error = $_.Exception.Message
    if ($Apply -and $report.stopped) {
        $report.rollback_attempted = $true
        try {
            $current = Get-AppTrees -AllowMissing
            Stop-Trees $current
            Copy-Item -LiteralPath (Join-Path $backup 'requirements-production.lock.txt') -Destination $lock -Force
            Install-Wheel $oldWheel
            Assert-Environment
            Assert-Version '2.8.4'
            $rollback = Start-And-Verify $oldIds $caddyPid '2.8.4'
            $report.rollback_process_pids = $rollback
            $report.rollback_verified = $true
            $report.status = 'rolled_back'
        } catch { $report.rollback_error = $_.Exception.Message }
    }
} finally {
    $report.completed_at = [DateTime]::UtcNow.ToString('o')
    [IO.File]::WriteAllText($output,($report | ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
    $report | ConvertTo-Json -Depth 7
}

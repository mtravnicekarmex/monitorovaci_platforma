param([switch]$Apply, [string]$Confirm)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$candidate = Join-Path $root 'artifacts/security/pip_26_2_1_candidate'
$python = Join-Path $root '.venv-production/Scripts/python.exe'
$verify = Join-Path $root 'scripts/verify_production_environment.py'
$bootstrap = Join-Path $root 'scripts/bootstrap_production_environment.ps1'
$newWheel = Join-Path $candidate 'wheels/pip-26.2.1-py3-none-any.whl'
$oldWheel = Join-Path $candidate 'wheels/pip-26.1.2-py3-none-any.whl'
$newVerify = Join-Path $candidate 'verify_production_environment.candidate.py'
$newBootstrap = Join-Path $candidate 'bootstrap_production_environment.candidate.ps1'
$oldVerify = Join-Path $candidate 'rollback_baseline/verify_production_environment.py'
$oldBootstrap = Join-Path $candidate 'rollback_baseline/bootstrap_production_environment.ps1'

if ($Apply -and $Confirm -cne 'DEPLOY_PIP_26_2_1') { throw 'Invalid deployment confirmation.' }

function Assert-Hash([string]$path, [string]$expected) {
    if (-not (Test-Path -LiteralPath $path) -or
        (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -cne $expected) {
        throw "Missing or changed deployment input: $(Split-Path $path -Leaf)"
    }
}

function Assert-Health {
    foreach ($url in @('http://127.0.0.1:8000/health/live', 'http://127.0.0.1:8001/_stcore/health')) {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 3
        if ($response.StatusCode -ne 200) { throw 'Application health check failed.' }
    }
}

function Assert-NoOtherPip {
    $processes = @(Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^(python|pythonw|pip|pip3)\.exe$' -and
        $_.CommandLine -match '(?i)(?:-m\s+pip\b|pip(?:3)?\.exe\b)'
    })
    if ($processes.Count) { throw 'Another pip process is active.' }
}

function Assert-Version([string]$version) {
    & $python -c 'import importlib.metadata, sys; assert importlib.metadata.version(sys.argv[1]) == sys.argv[2]' pip $version
    if ($LASTEXITCODE -ne 0) { throw "Installed pip version is not $version." }
}

function Assert-Environment {
    & $python $verify | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production environment verification failed.' }
    & $python -m pip check | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Production pip check failed.' }
}

function Install-Pip([string]$wheel) {
    & $python -m pip install --no-index --no-deps --force-reinstall $wheel | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Offline pip installation failed.' }
}

$report = [ordered]@{
    operation='deploy_pip_26_2_1'; captured_at=[DateTime]::UtcNow.ToString('o')
    mode=if($Apply){'apply'}else{'dry_run'}; status='preflight'
    installed=$false; source_updated=$false; rollback_attempted=$false; rollback_verified=$false
}
$output = Join-Path $candidate ('deployment_' + [DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss_fff') + '.json')
try {
    Assert-Hash $oldWheel '382FF9F685EE3BC25864F820AA50505825F10F5458FFFF07E30A6D96E5715CAB'
    Assert-Hash $newWheel '71138ADF1F4CA900CDB7D289C21B7494329F2332B6D85F0E1C42108C0384ED3E'
    Assert-Hash $verify '98CB9FF7D8A8A4DF9965ECEDA6CE45547390B6219A3643E182D354E02435D3AB'
    Assert-Hash $bootstrap '9FE91DE2D0B49E68F933B0E2E0AAFC40B21E44160901ED0888E6F1FB21393DB7'
    Assert-Hash $oldVerify '98CB9FF7D8A8A4DF9965ECEDA6CE45547390B6219A3643E182D354E02435D3AB'
    Assert-Hash $oldBootstrap '9FE91DE2D0B49E68F933B0E2E0AAFC40B21E44160901ED0888E6F1FB21393DB7'
    Assert-Hash $newVerify '7A837EBB292F6C6DD786F90F076C2FA999240D08A55D8182A3EAE7A1D2CBEE78'
    Assert-Hash $newBootstrap 'D55B2EC40DCCEBEB7D6D6ABE5CB9580999CAC1C3C4A9DE9AE8D99B845A45291A'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Production Python is missing.' }
    Assert-Version '26.1.2'
    Assert-Environment
    Assert-Health
    Assert-NoOtherPip
    if (-not $Apply) { $report.status='ready'; return }

    # pip is an installer and is not imported by the running application.
    # Keep the verifier/installation mismatch window within this one operation.
    Install-Pip $newWheel
    $report.installed=$true
    Copy-Item -LiteralPath $newVerify -Destination $verify -Force
    Copy-Item -LiteralPath $newBootstrap -Destination $bootstrap -Force
    $report.source_updated=$true
    Assert-Hash $verify '7A837EBB292F6C6DD786F90F076C2FA999240D08A55D8182A3EAE7A1D2CBEE78'
    Assert-Hash $bootstrap 'D55B2EC40DCCEBEB7D6D6ABE5CB9580999CAC1C3C4A9DE9AE8D99B845A45291A'
    Assert-Version '26.2.1'
    Assert-Environment
    Assert-Health
    $report.status='verified'
} catch {
    $report.status='failed'
    $report.error=$_.Exception.Message
    if ($Apply) {
        $report.rollback_attempted=$true
        try {
            Copy-Item -LiteralPath $oldVerify -Destination $verify -Force
            Copy-Item -LiteralPath $oldBootstrap -Destination $bootstrap -Force
            Install-Pip $oldWheel
            Assert-Version '26.1.2'
            Assert-Environment
            Assert-Health
            $report.rollback_verified=$true
        } catch {
            $report.rollback_error=$_.Exception.Message
        }
    }
} finally {
    $report.completed_at=[DateTime]::UtcNow.ToString('o')
    $report | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $output -Encoding UTF8
    $report | ConvertTo-Json -Depth 4
}
if ($report.status -ne 'ready' -and $report.status -ne 'verified') { exit 1 }

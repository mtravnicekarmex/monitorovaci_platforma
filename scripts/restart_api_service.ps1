param([switch]$Restart)

$ErrorActionPreference = 'Stop'
$apiProjectRoot = Split-Path -Parent $PSScriptRoot
$apiResultDir = Join-Path $apiProjectRoot 'artifacts/runtime'
$apiResultPath = Join-Path $apiResultDir 'api_restart_result.json'
$processes = @(Get-CimInstance Win32_Process)
$listeners = @(Get-NetTCPConnection -State Listen -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess -Unique)
if ($listeners.Count -ne 1) { throw 'Expected one API listener.' }
$apiProcess = $processes | Where-Object ProcessId -eq $listeners[0]
if (-not $apiProcess.CommandLine -or $apiProcess.CommandLine -notmatch 'uvicorn.*services\.api\.main:app') {
    throw 'API process identity could not be verified; administrator rights may be required.'
}
$rootProcess = $apiProcess
while ($true) {
    $parent = $processes | Where-Object ProcessId -eq $rootProcess.ParentProcessId
    if (-not $parent -or $parent.Name -ne 'python.exe' -or
        $parent.CommandLine -notmatch 'run_with_rotating_log\.py.*--log-name\s+api|uvicorn.*services\.api\.main:app') { break }
    $rootProcess = $parent
}
if (-not $rootProcess.ExecutablePath.StartsWith($apiProjectRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'API launcher is outside the project.'
}
$targets = @($rootProcess)
for ($generation = 0; $generation -lt 8; $generation++) {
    $knownIds = @($targets | ForEach-Object ProcessId)
    $children = @($processes | Where-Object {
        $_.ParentProcessId -in $knownIds -and $_.ProcessId -notin $knownIds
    })
    if ($children.Count -eq 0) { break }
    $targets += $children
}
if (@($targets | Where-Object Name -ne 'python.exe').Count -gt 0) {
    throw 'Unexpected process in the API tree.'
}
if (-not $Restart) { Write-Output 'Dry run: API listener and project process tree verified.'; return }

[void][System.IO.Directory]::CreateDirectory($apiResultDir)
$result = [ordered]@{ status = 'stopping'; live_verified = $false }
try {
    foreach ($target in ($targets | Sort-Object CreationDate -Descending)) {
        Stop-Process -Id $target.ProcessId -Force -ErrorAction SilentlyContinue
    }
    foreach ($target in $targets) {
        if (Get-Process -Id $target.ProcessId -ErrorAction SilentlyContinue) {
            Wait-Process -Id $target.ProcessId -Timeout 10 -ErrorAction SilentlyContinue
        }
        if (Get-Process -Id $target.ProcessId -ErrorAction SilentlyContinue) { throw 'Original API process remains.' }
    }
    $launcher = Join-Path $apiProjectRoot 'start_api_dashboard.bat'
    Start-Process -FilePath $env:ComSpec -ArgumentList @(
        '/d', '/c', ('""' + $launcher + '" api"')
    ) -WorkingDirectory $apiProjectRoot -WindowStyle Hidden
    $result.status = 'restart_launched'
    for ($attempt = 0; $attempt -lt 25; $attempt++) {
        Start-Sleep -Seconds 1
        try {
            $live = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health/live' -TimeoutSec 2
            $newListener = @(Get-NetTCPConnection -State Listen -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess -Unique)
            if ($live.status -eq 'ok' -and $newListener.Count -eq 1 -and $newListener[0] -notin @($targets | ForEach-Object ProcessId)) {
                $result.live_verified = $true
                $result.status = 'restarted'
                break
            }
        } catch { }
    }
} catch { $result.status = 'restart_not_verified' }
finally {
    [System.IO.File]::WriteAllText($apiResultPath, ($result | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false))
}
Write-Output ($result | ConvertTo-Json -Compress)

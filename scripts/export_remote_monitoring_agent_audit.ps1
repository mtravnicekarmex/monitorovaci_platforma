param(
    [Parameter(Mandatory = $true)]
    [string]$AgentRoot,

    [Parameter(Mandatory = $true)]
    [string]$OutputPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$Utf8NoBomEncoding = New-Object System.Text.UTF8Encoding($false)

function Get-RequiredPropertyValue {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Object,

        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $property = $Object.PSObject.Properties[$Name]
    if ($null -eq $property) {
        throw "Remote monitoring-agent audit is missing required property '$Name'."
    }
    return $property.Value
}

$resolvedAgentRoot = (Resolve-Path -LiteralPath $AgentRoot).Path
$runnerPath = Join-Path $resolvedAgentRoot 'run_monitoring_agent.py'
if (-not (Test-Path -LiteralPath $runnerPath)) {
    throw "Remote monitoring-agent runner was not found at '$runnerPath'."
}

$rawAuditPath = Join-Path $env:TEMP ('remote-monitoring-agent-audit-' + [guid]::NewGuid().ToString('N') + '.json')
try {
    Push-Location -LiteralPath $resolvedAgentRoot
    try {
        $rawAuditLines = & py -3.14 .\run_monitoring_agent.py --audit-state
        if ($LASTEXITCODE -ne 0) {
            throw "Remote monitoring-agent --audit-state failed with exit code $LASTEXITCODE."
        }
        [System.IO.File]::WriteAllText(
            $rawAuditPath,
            ($rawAuditLines -join [Environment]::NewLine),
            $Utf8NoBomEncoding
        )
    } finally {
        Pop-Location
    }

    $rawContent = Get-Content -LiteralPath $rawAuditPath -Raw -Encoding UTF8
    if ([string]::IsNullOrWhiteSpace($rawContent)) {
        throw 'Remote monitoring-agent audit output is empty.'
    }

    $payload = $rawContent | ConvertFrom-Json
    $event = Get-RequiredPropertyValue -Object $payload -Name 'event'
    if ($event -ne 'agent_state_audit') {
        throw "Remote monitoring-agent audit event must be 'agent_state_audit'."
    }

    $contractVersion = Get-RequiredPropertyValue -Object $payload -Name 'audit_contract_version'
    if ($contractVersion -ne 8) {
        throw 'Remote monitoring-agent audit contract version must be 8.'
    }

    $capturedAt = (Get-Date).ToUniversalTime().ToString('o')
    Add-Member -InputObject $payload -NotePropertyName 'captured_at' -NotePropertyValue $capturedAt -Force

    $targetPath = [IO.Path]::GetFullPath($OutputPath)
    if ([IO.Path]::GetFileName($targetPath).ToLowerInvariant() -eq '.env') {
        throw 'Refusing to write remote monitoring-agent audit to .env.'
    }
    $targetDirectory = [IO.Path]::GetDirectoryName($targetPath)
    if ([string]::IsNullOrWhiteSpace($targetDirectory)) {
        throw 'Remote monitoring-agent audit output directory could not be resolved.'
    }
    if (-not (Test-Path -LiteralPath $targetDirectory)) {
        New-Item -ItemType Directory -Path $targetDirectory -Force | Out-Null
    }

    $temporaryPath = Join-Path $targetDirectory (
        '.' + [IO.Path]::GetFileName($targetPath) + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
    )
    $payloadJson = $payload | ConvertTo-Json -Depth 64
    [System.IO.File]::WriteAllText(
        $temporaryPath,
        ($payloadJson + [Environment]::NewLine),
        $Utf8NoBomEncoding
    )
    Move-Item -LiteralPath $temporaryPath -Destination $targetPath -Force

    [pscustomobject]@{
        status = 'exported'
        output_path = $targetPath
        audit_contract_version = $contractVersion
        captured_at = $capturedAt
    } | ConvertTo-Json
} finally {
    if (Test-Path -LiteralPath $rawAuditPath) {
        Remove-Item -LiteralPath $rawAuditPath -Force
    }
}

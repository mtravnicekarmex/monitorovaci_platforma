param(
    [Parameter(Mandatory = $true)]
    [string]$InputPath,

    [string]$OutputPath = (Join-Path $PSScriptRoot '..\data\monitoring_agents\remote-agent-audit.json')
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

$sourcePath = (Resolve-Path -LiteralPath $InputPath).Path
if ([IO.Path]::GetFileName($sourcePath).ToLowerInvariant() -eq '.env') {
    throw 'Refusing to read .env as a remote monitoring-agent audit source.'
}

$sourceContent = Get-Content -LiteralPath $sourcePath -Raw -Encoding UTF8
if ([string]::IsNullOrWhiteSpace($sourceContent)) {
    throw 'Remote monitoring-agent audit source is empty.'
}

$payload = $sourceContent | ConvertFrom-Json
$event = Get-RequiredPropertyValue -Object $payload -Name 'event'
if ($event -ne 'agent_state_audit') {
    throw "Remote monitoring-agent audit event must be 'agent_state_audit'."
}

$contractVersion = Get-RequiredPropertyValue -Object $payload -Name 'audit_contract_version'
if ($contractVersion -ne 8) {
    throw 'Remote monitoring-agent audit contract version must be 8.'
}

$capturedAtProperty = $payload.PSObject.Properties['captured_at']
if ($null -eq $capturedAtProperty -or [string]::IsNullOrWhiteSpace([string]$capturedAtProperty.Value)) {
    $capturedAt = (Get-Date).ToUniversalTime().ToString('o')
    Add-Member -InputObject $payload -NotePropertyName 'captured_at' -NotePropertyValue $capturedAt -Force
} else {
    $capturedAt = [string]$capturedAtProperty.Value
}

$targetPath = [IO.Path]::GetFullPath($OutputPath)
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
    status = 'updated'
    output_path = $targetPath
    audit_contract_version = $contractVersion
    captured_at = $capturedAt
} | ConvertTo-Json

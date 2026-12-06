[CmdletBinding()]
param(
    [switch]$InstallOnly
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

# Keep the pinned version and archive digest in one place for local and Jenkins use.
$GitleaksVersion = '8.30.1'
$GitleaksSha256 = 'd29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e'
$RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$ToolsRoot = Join-Path $RepositoryRoot '.tools'
$InstallDirectory = Join-Path $ToolsRoot "gitleaks-$GitleaksVersion"
$GitleaksExecutable = Join-Path $InstallDirectory 'gitleaks.exe'
$ArchivePath = Join-Path $ToolsRoot "gitleaks_${GitleaksVersion}_windows_x64.zip"
$DownloadUrl = "https://github.com/gitleaks/gitleaks/releases/download/v$GitleaksVersion/gitleaks_${GitleaksVersion}_windows_x64.zip"

function Test-GitleaksVersion {
    param([Parameter(Mandatory = $true)][string]$Executable)

    if (-not (Test-Path -LiteralPath $Executable -PathType Leaf)) {
        throw "Pinned Gitleaks executable is missing: $Executable"
    }

    $versionOutput = & $Executable version 2>&1
    if ($LASTEXITCODE -ne 0 -or (($versionOutput -join ' ') -notmatch "(?<!\d)$GitleaksVersion(?!\d)")) {
        throw "Gitleaks executable did not report the pinned version $GitleaksVersion."
    }
}

New-Item -ItemType Directory -Path $ToolsRoot -Force | Out-Null

if (-not (Test-Path -LiteralPath $GitleaksExecutable -PathType Leaf)) {
    if (Test-Path -LiteralPath $InstallDirectory) {
        throw "Install directory exists without the expected executable; inspect it before retrying: $InstallDirectory"
    }

    if (-not (Test-Path -LiteralPath $ArchivePath -PathType Leaf)) {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $DownloadUrl -OutFile $ArchivePath -UseBasicParsing
    }

    $actualHash = (Get-FileHash -LiteralPath $ArchivePath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualHash -ne $GitleaksSha256) {
        throw "Gitleaks archive SHA-256 verification failed. The archive was left untouched at $ArchivePath."
    }

    New-Item -ItemType Directory -Path $InstallDirectory | Out-Null
    Expand-Archive -LiteralPath $ArchivePath -DestinationPath $InstallDirectory
}

Test-GitleaksVersion -Executable $GitleaksExecutable
Write-Host "Gitleaks $GitleaksVersion is ready."

if ($InstallOnly) {
    exit 0
}

# Ask Git for tracked and non-ignored untracked files. This avoids scanning local
# virtual environments, caches, and generated reports while still checking new
# source/configuration files before they are committed.
$repositoryFiles = @(& git -C $RepositoryRoot ls-files --cached --others --exclude-standard)
if ($LASTEXITCODE -ne 0) {
    throw 'Unable to enumerate repository files with Git; secret scanning cannot continue.'
}

$scanFailed = $false
$scannedFileCount = 0
foreach ($relativePath in $repositoryFiles) {
    if ([string]::IsNullOrWhiteSpace($relativePath)) {
        continue
    }

    $filePath = Join-Path $RepositoryRoot $relativePath
    if (-not (Test-Path -LiteralPath $filePath -PathType Leaf)) {
        continue
    }

    $scannedFileCount++
    $ErrorActionPreference = 'Continue'
    $fileOutput = & $GitleaksExecutable dir --verbose --redact=100 --no-banner --no-color $filePath 2>&1
    $fileExitCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($fileExitCode -ne 0) {
        $scanFailed = $true
        Write-Output ($fileOutput -join [Environment]::NewLine)
    }
}

# Also scan Git history so removing a secret from the current tree does not hide
# an earlier committed exposure. Gitleaks redacts findings in console output.
$ErrorActionPreference = 'Continue'
$historyOutput = & $GitleaksExecutable git --verbose --redact=100 --no-banner --no-color $RepositoryRoot 2>&1
$historyExitCode = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
if ($historyExitCode -ne 0) {
    $scanFailed = $true
    Write-Output ($historyOutput -join [Environment]::NewLine)
}

if ($scanFailed) {
    Write-Host 'Gitleaks found a finding or encountered a scan error. Review the redacted output above; the scan fails closed.' -ForegroundColor Red
    exit 1
}

Write-Host "Gitleaks scan passed: $scannedFileCount tracked or non-ignored files and Git history scanned. No report file containing sensitive material was written."
exit 0

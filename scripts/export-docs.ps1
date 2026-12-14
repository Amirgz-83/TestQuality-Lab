$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

Write-Host "=== TQL DOCUMENTATION EXPORT ==="

$Changes = git status --porcelain

if ($LASTEXITCODE -ne 0) {
    throw "Git status failed."
}

if ($Changes) {
    throw "Commit all project changes before exporting."
}

git fetch origin main

if ($LASTEXITCODE -ne 0) {
    throw "GitHub connection failed."
}

$Commit = (git rev-parse HEAD).Trim()
$RemoteCommit = (git rev-parse FETCH_HEAD).Trim()

if ($Commit -ne $RemoteCommit) {
    throw "Local and remote commits do not match."
}

Write-Host "GitHub synchronization: VERIFIED"

$ShortCommit = $Commit.Substring(0, 7)

$ExportDir = "E:\Projects\TestQuality-Lab-Exports"

New-Item -ItemType Directory `
    -Path $ExportDir -Force | Out-Null

$ArchiveName = "TestQuality-Lab-Docs-$ShortCommit.zip"
$ArchivePath = Join-Path $ExportDir $ArchiveName

$AllowedPaths = @(
    "README.md",
    "CHECKLIST.md",
    "PROJECT_STATUS.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "LICENSE",
    "docs",
    "results",
    "figures"
)

$TrackedPaths = git ls-tree --name-only $Commit

if ($LASTEXITCODE -ne 0) {
    throw "Unable to list tracked files."
}

$ExportPaths = @(
    $TrackedPaths | Where-Object {
        $AllowedPaths -contains $_
    }
)

if ($ExportPaths.Count -eq 0) {
    throw "No documentation files found."
}

git archive --format=zip `
    "--output=$ArchivePath" `
    $Commit @ExportPaths

if ($LASTEXITCODE -ne 0) {
    throw "Documentation export failed."
}

$Hash = (Get-FileHash `
    -LiteralPath $ArchivePath `
    -Algorithm SHA256).Hash

"$Hash  $ArchiveName" |
    Set-Content "$ArchivePath.sha256" -Encoding ascii

Write-Host "`n--- Export Report ---"
Write-Host "Commit: $Commit"
Write-Host "Archive: $ArchivePath"
Write-Host "SHA256: $Hash"
Write-Host "Size: $((Get-Item $ArchivePath).Length) bytes"

Write-Host "`nDOCUMENTATION EXPORT: PASSED" `
    -ForegroundColor Green

Invoke-Item $ExportDir

<#
.SYNOPSIS
    Safely copy reviewed local staging facade files into a local Git repository clone
    on a dedicated branch (chore/repo-facade) without auto-pushing.
.DESCRIPTION
    Defaults to dry-run preview unless -Apply is specified.
    Copies README.md (optional via -IncludeReadme), docs/assets/*, .github/ISSUE_TEMPLATE/*,
    and tools/release_guard.py. Never copies ABOUT_METADATA.json into the repo root.
.EXAMPLE
    .\scripts\apply_staging.ps1 -Staging .\staging\Zyntax -TargetRepo C:\Users\17hwliao\Documents\ChatGPT\Zyntax
.EXAMPLE
    .\scripts\apply_staging.ps1 -Staging .\staging\Zyntax -TargetRepo C:\Users\17hwliao\Documents\ChatGPT\Zyntax -IncludeReadme -Apply
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Staging,
    [Parameter(Mandatory = $true)]
    [string]$TargetRepo,
    [string]$Branch = "chore/repo-facade",
    [switch]$IncludeReadme,
    [switch]$AllowDirty,
    [switch]$Apply
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$stagingRoot = (Resolve-Path $Staging).Path
$targetRoot = (Resolve-Path $TargetRepo).Path

if (-not (Test-Path (Join-Path $targetRoot ".git"))) {
    Write-Error "TargetRepo does not appear to be a git repository: $targetRoot"
    exit 1
}

$copyMap = @(
    "docs\assets\readme-mark.svg",
    "docs\assets\social-preview.png",
    ".github\ISSUE_TEMPLATE\bug_report.yml",
    ".github\ISSUE_TEMPLATE\config.yml",
    "tools\release_guard.py"
)
if ($IncludeReadme) {
    $copyMap = @("README.md") + $copyMap
}

Write-Host "Target Repo : $targetRoot" -ForegroundColor Cyan
Write-Host "Staging Dir : $stagingRoot" -ForegroundColor Cyan
Write-Host "Branch Name : $Branch" -ForegroundColor Cyan
Write-Host "Files queued:" -ForegroundColor Cyan
foreach ($rel in $copyMap) {
    $src = Join-Path $stagingRoot $rel
    $exists = Test-Path $src
    Write-Host "  - $rel (exists: $exists)"
    if (-not $exists) {
        Write-Error "Missing staged file: $src"
        exit 2
    }
}

if (-not $Apply) {
    Write-Host "[DRY-RUN] No files copied and no branch created. Pass -Apply to execute locally." -ForegroundColor Yellow
    exit 0
}

$status = git -C $targetRoot status --porcelain
if ($status -and -not $AllowDirty) {
    Write-Error "Target repository has uncommitted changes. Commit/stash first or pass -AllowDirty."
    exit 3
}

$branchExists = git -C $targetRoot branch --list $Branch
if ($branchExists) {
    git -C $targetRoot checkout $Branch | Out-Null
} else {
    git -C $targetRoot checkout -b $Branch | Out-Null
}

foreach ($rel in $copyMap) {
    $src = Join-Path $stagingRoot $rel
    $dst = Join-Path $targetRoot $rel
    $dstDir = Split-Path -Parent $dst
    if (-not (Test-Path $dstDir)) {
        New-Item -ItemType Directory -Path $dstDir -Force | Out-Null
    }
    Copy-Item -Path $src -Destination $dst -Force
}

Write-Host "[APPLIED] Copied $($copyMap.Count) files onto local branch '$Branch'." -ForegroundColor Green
Write-Host "Next steps (manual review before any push):"
Write-Host "  git -C `"$targetRoot`" status"
Write-Host "  git -C `"$targetRoot`" diff"

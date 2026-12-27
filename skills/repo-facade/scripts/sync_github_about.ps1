<#
.SYNOPSIS
    Safely synchronize GitHub repository About metadata (description, homepage, and up to 20 topics)
    from local staging ABOUT_METADATA.json files via GitHub REST API.
.DESCRIPTION
    Defaults to -DryRun ($true) so no remote GitHub settings are changed until explicitly invoked
    with -Apply and a valid $env:GITHUB_TOKEN (repo scope / Administration write).
    Compatible with Windows PowerShell 5.1 and PowerShell 7+.
.EXAMPLE
    .\scripts\sync_github_about.ps1 -Metadata .\staging\Zyntax\ABOUT_METADATA.json
.EXAMPLE
    $env:GITHUB_TOKEN = "ghp_..."
    .\scripts\sync_github_about.ps1 -BatchDir .\staging -Apply
#>
param(
    [string]$Metadata,
    [string]$BatchDir,
    [switch]$DryRun,
    [switch]$Apply
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if ($DryRun -and $Apply) {
    Write-Error "Cannot combine -DryRun and -Apply."
    exit 1
}

$files = @()
if ($Metadata) {
    $files += (Resolve-Path $Metadata).Path
}
if ($BatchDir) {
    $resolvedBatch = (Resolve-Path $BatchDir).Path
    $files += Get-ChildItem -Path $resolvedBatch -Recurse -Filter "ABOUT_METADATA.json" | ForEach-Object { $_.FullName }
}
if ($files.Count -eq 0) {
    Write-Error "Provide -Metadata <path> or -BatchDir <staging-dir>."
    exit 1
}

$token = $env:GITHUB_TOKEN
if ($Apply -and -not $token) {
    Write-Error "Missing GITHUB_TOKEN environment variable. Set `$env:GITHUB_TOKEN before passing -Apply."
    exit 2
}

$headers = @{
    "Accept"               = "application/vnd.github+json"
    "X-GitHub-Api-Version" = "2022-11-28"
    "User-Agent"           = "repo-facade-sync"
}
if ($token) {
    $headers["Authorization"] = "Bearer $token"
}

foreach ($file in $files) {
    $meta = Get-Content -Path $file -Raw -Encoding UTF8 | ConvertFrom-Json
    $owner = $meta.owner
    $repo = $meta.repo
    $desc = [string]$meta.description
    $homeUrl = [string]$meta.homepage
    $topics = @($meta.topics)

    if ($desc.Length -gt 350) {
        Write-Error "[$owner/$repo] description exceeds 350 chars ($($desc.Length)). Aborting."
        exit 3
    }
    if ($topics.Count -gt 20) {
        Write-Error "[$owner/$repo] topics exceed 20 tags ($($topics.Count)). Aborting."
        exit 3
    }

    Write-Host "=== $owner/$repo ===" -ForegroundColor Cyan
    Write-Host "  Description ($($desc.Length) chars): $desc"
    Write-Host "  Homepage: $(if ($homeUrl) { $homeUrl } else { '(unchanged/empty)' })"
    Write-Host "  Topics ($($topics.Count)/20): $($topics -join ', ')"
    Write-Host "  Social Preview (manual upload in GitHub Settings): $($meta.social_preview_path)"

    if (-not $Apply) {
        Write-Host "  [DRY-RUN] No remote GitHub API call made. Pass -Apply to execute." -ForegroundColor Yellow
        continue
    }

    $repoBody = @{ description = $desc }
    if ($homeUrl) {
        $repoBody["homepage"] = $homeUrl
    }
    $repoJson = $repoBody | ConvertTo-Json -Compress
    $repoBytes = [System.Text.Encoding]::UTF8.GetBytes($repoJson)

    Invoke-RestMethod `
        -Method Patch `
        -Uri "https://api.github.com/repos/$owner/$repo" `
        -Headers $headers `
        -ContentType "application/json; charset=utf-8" `
        -Body $repoBytes | Out-Null

    $topicsJson = (@{ names = $topics } | ConvertTo-Json -Compress)
    $topicsBytes = [System.Text.Encoding]::UTF8.GetBytes($topicsJson)

    Invoke-RestMethod `
        -Method Put `
        -Uri "https://api.github.com/repos/$owner/$repo/topics" `
        -Headers $headers `
        -ContentType "application/json; charset=utf-8" `
        -Body $topicsBytes | Out-Null

    Write-Host "  [APPLIED] Updated Description, Homepage, and $($topics.Count) Topics on GitHub." -ForegroundColor Green
}

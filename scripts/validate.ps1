param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRootPath = [System.IO.Path]::GetFullPath($RepoRoot)
$manifestPath = Join-Path $repoRootPath "skills.json"
$errors = [System.Collections.Generic.List[string]]::new()

function Add-ValidationError {
    param([string]$Message)
    $errors.Add($Message)
}

if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "找不到 skill 清单：$manifestPath"
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$licensePath = Join-Path $repoRootPath "LICENSE"

if (-not (Test-Path -LiteralPath $licensePath -PathType Leaf)) {
    Add-ValidationError "根目录缺少 LICENSE。"
}
else {
    $license = Get-Content -LiteralPath $licensePath -Raw
    if ($license -notmatch "GNU GENERAL PUBLIC LICENSE" -or $license -notmatch "Version 3") {
        Add-ValidationError "根目录 LICENSE 不是 GPL 版本 3 文本。"
    }
}

$declaredNames = @()

foreach ($skill in $manifest.skills) {
    $declaredNames += [string]$skill.name
    $skillPath = [System.IO.Path]::GetFullPath(
        (Join-Path $repoRootPath $skill.path)
    )

    if (-not $skillPath.StartsWith(
        $repoRootPath + [System.IO.Path]::DirectorySeparatorChar,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        Add-ValidationError "$($skill.name)：路径越出仓库。"
        continue
    }

    $skillFile = Join-Path $skillPath "SKILL.md"
    $localLicense = Join-Path $skillPath "LICENSE"
    $agentFile = Join-Path $skillPath "agents\openai.yaml"

    if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
        Add-ValidationError "$($skill.name)：缺少 SKILL.md。"
        continue
    }
    if (-not (Test-Path -LiteralPath $localLicense -PathType Leaf)) {
        Add-ValidationError "$($skill.name)：缺少独立 LICENSE。"
    }
    if (-not (Test-Path -LiteralPath $agentFile -PathType Leaf)) {
        Add-ValidationError "$($skill.name)：缺少 agents/openai.yaml。"
    }

    $content = Get-Content -LiteralPath $skillFile -Raw
    $nameMatch = [regex]::Match($content, "(?m)^name:\s*[`"']?([^`"'\r\n]+)")
    $versionMatch = [regex]::Match(
        $content,
        "(?m)^\s{2}version:\s*[`"']?([^`"'\r\n]+)"
    )
    $licenseMatch = [regex]::Match(
        $content,
        "(?m)^license:\s*[`"']?([^`"'\r\n]+)"
    )

    if (-not $nameMatch.Success -or $nameMatch.Groups[1].Value.Trim() -ne $skill.name) {
        Add-ValidationError "$($skill.name)：SKILL.md 的 name 与清单不一致。"
    }
    if (-not $versionMatch.Success -or $versionMatch.Groups[1].Value.Trim() -ne $skill.version) {
        Add-ValidationError "$($skill.name)：SKILL.md 的 version 与清单不一致。"
    }
    if (-not $licenseMatch.Success -or $licenseMatch.Groups[1].Value.Trim() -ne "GPL-3.0-only") {
        Add-ValidationError "$($skill.name)：SKILL.md 的 license 必须为 GPL-3.0-only。"
    }

    $linkMatches = [regex]::Matches($content, "\]\(([^)]+)\)")
    foreach ($linkMatch in $linkMatches) {
        $link = $linkMatch.Groups[1].Value.Trim()
        if (
            $link -eq "" -or
            $link.StartsWith("#") -or
            $link -match "^[a-zA-Z][a-zA-Z0-9+.-]*:"
        ) {
            continue
        }

        $pathOnly = ($link -split "#", 2)[0]
        $pathOnly = [System.Uri]::UnescapeDataString($pathOnly).Replace("/", "\")
        $resolvedLink = [System.IO.Path]::GetFullPath((Join-Path $skillPath $pathOnly))

        if (-not $resolvedLink.StartsWith(
            $repoRootPath + [System.IO.Path]::DirectorySeparatorChar,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            Add-ValidationError "$($skill.name)：相对链接越出仓库：$link"
            continue
        }

        if (-not (Test-Path -LiteralPath $resolvedLink)) {
            Add-ValidationError "$($skill.name)：相对链接不存在：$link"
        }
    }
}

$actualNames = @(
    Get-ChildItem -LiteralPath (Join-Path $repoRootPath "skills") -Directory |
        ForEach-Object { $_.Name }
)

foreach ($actualName in $actualNames) {
    if ($declaredNames -notcontains $actualName) {
        Add-ValidationError "目录 skills/$actualName 未登记在 skills.json。"
    }
}

if ($errors.Count -gt 0) {
    Write-Host "Zyntax 校验失败：" -ForegroundColor Red
    foreach ($validationError in $errors) {
        Write-Host " - $validationError" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Zyntax 校验通过。" -ForegroundColor Green
Write-Host "Skills: $($declaredNames -join ', ')"

param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRootPath = [System.IO.Path]::GetFullPath($RepoRoot)
$manifestPath = Join-Path $repoRootPath "skills.json"
$errors = [System.Collections.Generic.List[string]]::new()
$pathComparison = [System.StringComparison]::Ordinal
if ([System.IO.Path]::DirectorySeparatorChar -eq '\') {
    $pathComparison = [System.StringComparison]::OrdinalIgnoreCase
}

function Add-ValidationError {
    param([string]$Message)
    $errors.Add($Message)
}

function Test-PathWithin {
    param(
        [Parameter(Mandatory = $true)][string]$Candidate,
        [Parameter(Mandatory = $true)][string]$Root
    )

    $candidatePath = [System.IO.Path]::GetFullPath($Candidate)
    $rootPath = [System.IO.Path]::GetFullPath($Root)
    $separator = [string][System.IO.Path]::DirectorySeparatorChar
    $rootPrefix = $rootPath
    if (-not $rootPath.EndsWith($separator)) {
        $rootPrefix = $rootPath + $separator
    }

    if ($candidatePath.Equals($rootPath, $pathComparison)) {
        return $true
    }
    return $candidatePath.StartsWith($rootPrefix, $pathComparison)
}

function Test-MarkdownLinks {
    param(
        [Parameter(Mandatory = $true)][string]$DocumentPath,
        [Parameter(Mandatory = $true)][string]$SkillName
    )

    $content = Get-Content -LiteralPath $DocumentPath -Raw
    $linkMatches = [regex]::Matches($content, "\]\(([^)]+)\)")
    $documentDirectory = Split-Path -Parent $DocumentPath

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
        try {
            $pathOnly = [System.Uri]::UnescapeDataString($pathOnly).Replace("/", "\")
        }
        catch {
            Add-ValidationError "${SkillName}: cannot parse relative link: $link"
            continue
        }

        $resolvedLink = [System.IO.Path]::GetFullPath(
            (Join-Path $documentDirectory $pathOnly)
        )

        if (-not (Test-PathWithin -Candidate $resolvedLink -Root $repoRootPath)) {
            Add-ValidationError "${SkillName}: relative link escapes the repository: $link"
            continue
        }

        if (-not (Test-Path -LiteralPath $resolvedLink)) {
            Add-ValidationError "${SkillName}: relative link does not exist: $link"
        }
    }
}

if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "Cannot find skill manifest: $manifestPath"
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$licensePath = Join-Path $repoRootPath "LICENSE"

if (-not (Test-Path -LiteralPath $licensePath -PathType Leaf)) {
    Add-ValidationError "Root LICENSE is missing."
}
if (Test-Path -LiteralPath $licensePath -PathType Leaf) {
    $license = Get-Content -LiteralPath $licensePath -Raw
    if ($license -notmatch "Apache License" -or $license -notmatch "Version 2\.0, January 2004") {
        Add-ValidationError "Root LICENSE is not Apache License 2.0 text."
    }
}

$declaredNames = @()
$seenNames = @{}

foreach ($skill in $manifest.skills) {
    $name = [string]$skill.name
    if (
        [string]::IsNullOrWhiteSpace($name) -or
        $name.Trim() -ne $name -or
        $name -in @(".", "..") -or
        $name.IndexOfAny([char[]]@('\', '/')) -ge 0 -or
        $name -match '[\x00-\x1F<>:"|?*]'
    ) {
        Add-ValidationError "Unsafe skill name in manifest: $name"
        continue
    }
    if ($seenNames.ContainsKey($name)) {
        Add-ValidationError "Duplicate skill name in manifest: $name"
        continue
    }
    $seenNames[$name] = $true
    $declaredNames += $name

    if ([string]$skill.license -ne "Apache-2.0") {
        Add-ValidationError "${name}: manifest license must be Apache-2.0."
    }

    $skillPath = [System.IO.Path]::GetFullPath(
        (Join-Path $repoRootPath $skill.path)
    )
    if (-not (Test-PathWithin -Candidate $skillPath -Root $repoRootPath)) {
        Add-ValidationError "${name}: path escapes the repository."
        continue
    }

    $skillFile = Join-Path $skillPath "SKILL.md"
    $localLicense = Join-Path $skillPath "LICENSE"
    $agentFile = Join-Path $skillPath "agents\openai.yaml"

    if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
        Add-ValidationError "${name}: SKILL.md is missing."
        continue
    }
    if (-not (Test-Path -LiteralPath $localLicense -PathType Leaf)) {
        Add-ValidationError "${name}: standalone LICENSE is missing."
    }
    if (Test-Path -LiteralPath $localLicense -PathType Leaf) {
        $localLicenseText = Get-Content -LiteralPath $localLicense -Raw
        if (
            $localLicenseText.Trim() -cne $license.Trim() -or
            $localLicenseText -notmatch "Apache License" -or
            $localLicenseText -notmatch "Version 2\.0, January 2004"
        ) {
            Add-ValidationError "${name}: standalone LICENSE is not Apache License 2.0 text."
        }
    }
    if (-not (Test-Path -LiteralPath $agentFile -PathType Leaf)) {
        Add-ValidationError "${name}: agents/openai.yaml is missing."
    }
    if (Test-Path -LiteralPath $agentFile -PathType Leaf) {
        $agentContent = Get-Content -LiteralPath $agentFile -Raw
        if (
            $agentContent -notmatch "(?m)^interface:" -or
            $agentContent -notmatch "(?m)^\s{2}display_name:" -or
            $agentContent -notmatch "(?m)^\s{2}short_description:"
        ) {
            Add-ValidationError "${name}: agents/openai.yaml is missing required fields."
        }
    }

    $content = Get-Content -LiteralPath $skillFile -Raw
    $nameMatch = [regex]::Match($content, '(?m)^name:\s*([^\r\n]+)')
    $versionMatch = [regex]::Match(
        $content,
        '(?m)^\s{2}version:\s*([^\r\n]+)'
    )
    $licenseMatch = [regex]::Match(
        $content,
        '(?m)^license:\s*([^\r\n]+)'
    )

    if (-not $nameMatch.Success -or $nameMatch.Groups[1].Value.Trim() -ne $name) {
        Add-ValidationError "${name}: SKILL.md name does not match the manifest."
    }
    $versionValue = $versionMatch.Groups[1].Value.Trim().Trim([char[]]@('"', "'"))
    $licenseValue = $licenseMatch.Groups[1].Value.Trim().Trim([char[]]@('"', "'"))

    if (-not $versionMatch.Success -or $versionValue -ne $skill.version) {
        Add-ValidationError "${name}: SKILL.md version does not match the manifest."
    }
    if (-not $licenseMatch.Success -or $licenseValue -ne "Apache-2.0") {
        Add-ValidationError "${name}: SKILL.md license must be Apache-2.0."
    }

    $markdownFiles = @(
        Get-ChildItem -LiteralPath $skillPath -Filter "*.md" -File -Recurse
    )
    foreach ($markdownFile in $markdownFiles) {
        Test-MarkdownLinks -DocumentPath $markdownFile.FullName -SkillName $name
    }
}

$skillsDirectory = Join-Path $repoRootPath "skills"
if (-not (Test-Path -LiteralPath $skillsDirectory -PathType Container)) {
    Add-ValidationError "skills directory is missing."
}
if (Test-Path -LiteralPath $skillsDirectory -PathType Container) {
    $actualNames = @(
        Get-ChildItem -LiteralPath $skillsDirectory -Directory |
            ForEach-Object { $_.Name }
    )

    foreach ($actualName in $actualNames) {
        if ($declaredNames -notcontains $actualName) {
            Add-ValidationError "Directory skills/$actualName is not listed in skills.json."
        }
    }
}

if ($errors.Count -gt 0) {
    Write-Host "Zyntax validation failed:" -ForegroundColor Red
    foreach ($validationError in $errors) {
        Write-Host " - $validationError" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Zyntax validation passed." -ForegroundColor Green
Write-Host "Skills: $($declaredNames -join ', ')"

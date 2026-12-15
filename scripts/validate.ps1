param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRootPath = (Resolve-Path -LiteralPath $RepoRoot).ProviderPath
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

# Preserve Chinese paths and diagnostics in redirected Windows PowerShell output.
if ([Console]::IsOutputRedirected) {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
}

function Read-Utf8Text {
    param([Parameter(Mandatory = $true)][string]$Path)
    return [System.IO.File]::ReadAllText($Path, [System.Text.UTF8Encoding]::new($false))
}

function Test-ReadmeVersions {
    param([string]$Path, $Skills)

    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        Add-ValidationError 'README.md is missing.'
        return
    }
    # Ignore example tables in fenced blocks and HTML comments.
    $markdown = Read-Utf8Text -Path $Path
    $markdown = [regex]::Replace($markdown, '(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*\r?$', '')
    $markdown = [regex]::Replace($markdown, '(?s)<!--.*?-->', '')
    $section = [regex]::Match($markdown, '(?ms)^##[ \t]+能力[ \t]*\r?\n(.*?)(?=^##[ \t]|\z)')
    if (-not $section.Success) {
        Add-ValidationError 'README.md: missing ## 能力 section.'
        return
    }
    foreach ($skill in $Skills) {
        $name = [regex]::Escape($skill.name)
        $pathPattern = [regex]::Escape($skill.path + '/SKILL.md')
        $label = '(?:`' + $name + '`|' + $name + ')'
        $cell = '(?:\[' + $label + '\]\(' + $pathPattern + '\)|' + $label + ')'
        # Match the visible third column, not an arbitrary trailing cell.
        $pattern = '(?m)^\|[ \t]*' + $cell + '[ \t]*\|(?:\\\||[^|\r\n])*\|[ \t]*(`?)([^`|\s]+)\1[ \t]*\|[ \t]*\r?$'
        $rows = [regex]::Matches($section.Groups[1].Value, $pattern)
        if ($rows.Count -ne 1) {
            Add-ValidationError "$($skill.name): expected one README.md version row in ## 能力."
        }
        elseif ($rows[0].Groups[2].Value -cne $skill.version) {
            Add-ValidationError "$($skill.name): README.md version $($rows[0].Groups[2].Value) does not match skills.json $($skill.version)."
        }
    }
}

function Test-RuleIndex {
    # -RepoRoot selects data to validate. Run the checker beside this script.
    $ruleScript = Join-Path $PSScriptRoot 'build_rule_index.py'
    $repoScript = Join-Path $repoRootPath (Join-Path 'scripts' 'build_rule_index.py')
    if (-not (Test-Path -LiteralPath $ruleScript -PathType Leaf) -or
        -not (Test-Path -LiteralPath $repoScript -PathType Leaf)) {
        Add-ValidationError 'Missing scripts/build_rule_index.py.'
        return
    }
    $ErrorActionPreference = 'Continue'
    $pythonExe = $null
    foreach ($command in @('python', 'python3')) {
        $candidate = Get-Command $command -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($candidate) {
            & $candidate.Source -c 'import sys; sys.exit(sys.version_info.major != 3)' 2>$null
            if ($LASTEXITCODE -eq 0) {
                $pythonExe = $candidate.Source
                break
            }
        }
    }
    if (-not $pythonExe) {
        Add-ValidationError 'Rule validation requires Python 3 (python or python3 on PATH).'
        return
    }

    # Windows PowerShell treats redirected native stderr as error records.
    # Keep every diagnostic and use the process exit code for the verdict.
    $previousEncoding = $env:PYTHONIOENCODING
    try {
        $env:PYTHONIOENCODING = [Console]::OutputEncoding.WebName
        $output = & $pythonExe $ruleScript --repo-root $repoRootPath --check 2>&1
        $result = $LASTEXITCODE
    }
    finally {
        $env:PYTHONIOENCODING = $previousEncoding
    }
    if ($result -ne 0) {
        Add-ValidationError "Rule index check failed (exit $result)."
        foreach ($line in $output) { Add-ValidationError ([string]$line) }
    }
    else {
        foreach ($line in $output) { Write-Host $line }
    }
}

function Test-SceneCommands {
    $cmdScript = Join-Path $PSScriptRoot 'build_commands.py'
    $repoCommandsDir = Join-Path $repoRootPath 'commands'
    $repoCmdScript = Join-Path $repoRootPath (Join-Path 'scripts' 'build_commands.py')
    $repoScenes = Join-Path $repoCommandsDir 'scenes.json'
    if (-not (Test-Path -LiteralPath $repoCommandsDir) -and
        -not (Test-Path -LiteralPath $repoCmdScript -PathType Leaf)) {
        return
    }
    if (-not (Test-Path -LiteralPath $repoScenes -PathType Leaf)) {
        Add-ValidationError 'Missing commands/scenes.json.'
        return
    }
    if (-not (Test-Path -LiteralPath $cmdScript -PathType Leaf)) {
        Add-ValidationError 'Missing scripts/build_commands.py.'
        return
    }
    $ErrorActionPreference = 'Continue'
    $pythonExe = $null
    foreach ($command in @('python', 'python3')) {
        $candidate = Get-Command $command -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($candidate) {
            & $candidate.Source -c 'import sys; sys.exit(sys.version_info.major != 3)' 2>$null
            if ($LASTEXITCODE -eq 0) {
                $pythonExe = $candidate.Source
                break
            }
        }
    }
    if (-not $pythonExe) {
        Add-ValidationError 'Command validation requires Python 3 (python or python3 on PATH).'
        return
    }

    $previousEncoding = $env:PYTHONIOENCODING
    try {
        $env:PYTHONIOENCODING = [Console]::OutputEncoding.WebName
        $output = & $pythonExe $cmdScript --repo-root $repoRootPath --check 2>&1
        $result = $LASTEXITCODE
    }
    finally {
        $env:PYTHONIOENCODING = $previousEncoding
    }
    if ($result -ne 0) {
        Add-ValidationError "Scene command check failed (exit $result)."
        foreach ($line in $output) { Add-ValidationError ([string]$line) }
    }
    else {
        foreach ($line in $output) { Write-Host $line }
    }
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

    $content = Read-Utf8Text -Path $DocumentPath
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
            $pathOnly = [System.Uri]::UnescapeDataString($pathOnly).Replace([char]'/', [System.IO.Path]::DirectorySeparatorChar)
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

$manifest = Read-Utf8Text -Path $manifestPath | ConvertFrom-Json
$licensePath = Join-Path $repoRootPath "LICENSE"
$license = ''

if (-not (Test-Path -LiteralPath $licensePath -PathType Leaf)) {
    Add-ValidationError "Root LICENSE is missing."
}
if (Test-Path -LiteralPath $licensePath -PathType Leaf) {
    $license = Read-Utf8Text -Path $licensePath
    if ($license -notmatch "Apache License" -or $license -notmatch "Version 2\.0, January 2004") {
        Add-ValidationError "Root LICENSE is not Apache License 2.0 text."
    }
}

Test-ReadmeVersions -Path (Join-Path $repoRootPath 'README.md') -Skills $manifest.skills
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
    $agentFile = Join-Path $skillPath (Join-Path "agents" "openai.yaml")

    if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) {
        Add-ValidationError "${name}: SKILL.md is missing."
    }
    if (-not (Test-Path -LiteralPath $localLicense -PathType Leaf)) {
        Add-ValidationError "${name}: standalone LICENSE is missing."
    }
    if (Test-Path -LiteralPath $localLicense -PathType Leaf) {
        $localLicenseText = Read-Utf8Text -Path $localLicense
        if (
            ($license -and $localLicenseText.Trim() -cne $license.Trim()) -or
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
        $agentContent = Read-Utf8Text -Path $agentFile
        if (
            $agentContent -notmatch "(?m)^interface:" -or
            $agentContent -notmatch "(?m)^\s{2}display_name:" -or
            $agentContent -notmatch "(?m)^\s{2}short_description:"
        ) {
            Add-ValidationError "${name}: agents/openai.yaml is missing required fields."
        }
    }

    if (-not (Test-Path -LiteralPath $skillFile -PathType Leaf)) { continue }
    $content = Read-Utf8Text -Path $skillFile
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

Test-RuleIndex
Test-SceneCommands

if ($errors.Count -gt 0) {
    Write-Host "Zyntax validation failed:" -ForegroundColor Red
    foreach ($validationError in $errors) {
        Write-Host " - $validationError" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Zyntax validation passed." -ForegroundColor Green
Write-Host "Skills: $($declaredNames -join ', ')"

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

function Invoke-PythonCheck {
    param([string]$Label, [string]$ScriptPath, [string[]]$Arguments)

    if (-not (Test-Path -LiteralPath $ScriptPath -PathType Leaf)) {
        Add-ValidationError "Missing checker: $ScriptPath"
        return
    }
    $ErrorActionPreference = 'Continue'
    if (-not $script:pythonExe) {
        foreach ($command in @('python', 'python3')) {
            $candidate = Get-Command $command -CommandType Application -ErrorAction SilentlyContinue |
                Select-Object -First 1
            if ($candidate) {
                & $candidate.Source -B -c 'import sys; sys.exit(sys.version_info.major != 3)' 2>$null
                if ($LASTEXITCODE -eq 0) {
                    $script:pythonExe = $candidate.Source
                    break
                }
            }
        }
    }
    if (-not $script:pythonExe) {
        Add-ValidationError "$Label requires Python 3 (python or python3 on PATH)."
        return
    }

    # Windows PowerShell wraps redirected native stderr as error records.
    $previousEncoding = $env:PYTHONIOENCODING
    try {
        $env:PYTHONIOENCODING = [Console]::OutputEncoding.WebName
        $output = & $script:pythonExe -B $ScriptPath @Arguments 2>&1
        $result = $LASTEXITCODE
    }
    finally {
        $env:PYTHONIOENCODING = $previousEncoding
    }
    if ($result -ne 0) {
        Add-ValidationError "$Label check failed (exit $result)."
        foreach ($line in $output) { Add-ValidationError ([string]$line) }
    }
    else {
        foreach ($line in $output) { Write-Host $line }
    }
}

# -RepoRoot selects data only. Never run a checker supplied by the target.
$script:pythonExe = $null
$checkArgs = @('--repo-root', $repoRootPath, '--check')

function Test-RuleIndex {
    if (-not (Test-Path -LiteralPath (Join-Path $repoRootPath 'scripts/build_rule_index.py') -PathType Leaf)) {
        Add-ValidationError 'Missing scripts/build_rule_index.py.'
        return
    }
    Invoke-PythonCheck 'Rule index' (Join-Path $PSScriptRoot 'build_rule_index.py') $checkArgs
}

function Test-SceneCommands {
    if (-not (Test-Path -LiteralPath (Join-Path $repoRootPath 'commands')) -and
        -not (Test-Path -LiteralPath (Join-Path $repoRootPath 'scripts/build_commands.py') -PathType Leaf)) {
        return
    }
    if (-not (Test-Path -LiteralPath (Join-Path $repoRootPath 'commands/scenes.json') -PathType Leaf)) {
        Add-ValidationError 'Missing commands/scenes.json.'
        return
    }
    Invoke-PythonCheck 'Scene command' (Join-Path $PSScriptRoot 'build_commands.py') $checkArgs
}

function Test-Evals {
    if (Test-Path -LiteralPath (Join-Path $repoRootPath 'evals')) {
        Invoke-PythonCheck 'Eval' (Join-Path $PSScriptRoot 'run_evals.py') $checkArgs
    }
}

function Test-VisualGateStarter {
    $relative = 'skills/personal-frontend/scripts/check_visual_gate.py'
    $assets = Join-Path $repoRootPath 'skills/personal-frontend/assets'
    $checker = Join-Path (Split-Path -Parent $PSScriptRoot) $relative
    foreach ($suffix in @('', '-pop-zine')) {
        $starter = Join-Path $assets "starter$suffix"
        $tokens = Join-Path $assets "tokens$suffix.css"
        Invoke-PythonCheck "Visual gate starter$suffix" $checker @('--target', $starter, '--tokens', $tokens)
    }
}

function Test-RepoFacade {
    $facadeDir = Join-Path $repoRootPath 'skills/repo-facade'
    if (-not (Test-Path -LiteralPath $facadeDir -PathType Container)) {
        return
    }
    $schemaPath = Join-Path $facadeDir 'schemas/profile.schema.json'
    if (-not (Test-Path -LiteralPath $schemaPath -PathType Leaf)) {
        Add-ValidationError 'repo-facade: missing schemas/profile.schema.json.'
    } else {
        try {
            $schema = Read-Utf8Text -Path $schemaPath | ConvertFrom-Json
            if (-not $schema.required -or $schema.required.Count -lt 10) {
                Add-ValidationError 'repo-facade: profile.schema.json required list looks incomplete.'
            }
        }
        catch {
            Add-ValidationError "repo-facade: invalid JSON in profile.schema.json: $_"
        }
    }

    $tplGuard = Join-Path $facadeDir 'templates/release_guard.py'
    $rootGuard = Join-Path $repoRootPath 'tools/release_guard.py'
    if (-not (Test-Path -LiteralPath $tplGuard -PathType Leaf)) {
        Add-ValidationError 'repo-facade: missing templates/release_guard.py.'
    } elseif (Test-Path -LiteralPath $rootGuard -PathType Leaf) {
        $tplNorm = (Read-Utf8Text -Path $tplGuard) -replace "`r`n", "`n"
        $rootNorm = (Read-Utf8Text -Path $rootGuard) -replace "`r`n", "`n"
        if ($tplNorm -cne $rootNorm) {
            Add-ValidationError 'repo-facade: tools/release_guard.py drifted from skills/repo-facade/templates/release_guard.py.'
        }
    }

    $requiredScripts = @(
        'scripts/facade_rules.py',
        'scripts/repo_facade_hook.py',
        'scripts/audit_repo.py',
        'scripts/render_assets.py',
        'scripts/generate_facade.py',
        'scripts/verify_facade.py',
        'scripts/run_pipeline.py',
        'scripts/apply_staging.ps1',
        'scripts/sync_github_about.ps1'
    )
    foreach ($rel in $requiredScripts) {
        $full = Join-Path $facadeDir $rel
        if (-not (Test-Path -LiteralPath $full -PathType Leaf)) {
            Add-ValidationError "repo-facade: missing required script $rel."
        }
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
Test-Evals
Test-VisualGateStarter
Test-RepoFacade

if ($errors.Count -gt 0) {
    Write-Host "Zyntax validation failed:" -ForegroundColor Red
    foreach ($validationError in $errors) {
        Write-Host " - $validationError" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Zyntax validation passed." -ForegroundColor Green
Write-Host "Skills: $($declaredNames -join ', ')"

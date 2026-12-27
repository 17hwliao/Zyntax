[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$SkillsRoot,

    [ValidateSet("Codex", "Antigravity", "Claude", "Custom")]
    [string]$Target = "Codex",

    [ValidateSet("Junction", "Copy")]
    [string]$Mode = "Junction",

    [switch]$BackupExisting,

    [switch]$InstallCommands
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$manifestPath = Join-Path $repoRoot "skills.json"
$pathComparison = if ([System.IO.Path]::DirectorySeparatorChar -eq '\') {
    [System.StringComparison]::OrdinalIgnoreCase
} else {
    [System.StringComparison]::Ordinal
}

function Test-PathWithin {
    param(
        [Parameter(Mandatory = $true)][string]$Candidate,
        [Parameter(Mandatory = $true)][string]$Root
    )

    $candidatePath = [System.IO.Path]::GetFullPath($Candidate)
    $rootPath = [System.IO.Path]::GetFullPath($Root)
    $separator = [string][System.IO.Path]::DirectorySeparatorChar
    $rootPrefix = if ($rootPath.EndsWith($separator)) {
        $rootPath
    } else {
        $rootPath + $separator
    }

    return $candidatePath.Equals($rootPath, $pathComparison) -or
        $candidatePath.StartsWith($rootPrefix, $pathComparison)
}

function Restore-BackedUpSkill {
    param(
        [Parameter(Mandatory = $true)][string]$Backup,
        [Parameter(Mandatory = $true)][string]$Destination
    )

    if (-not (Test-Path -LiteralPath $Backup)) {
        return
    }

    if (Test-Path -LiteralPath $Destination) {
        Remove-Item -LiteralPath $Destination -Recurse -Force
    }
    Move-Item -LiteralPath $Backup -Destination $Destination
    Write-Host "Install failed; restored the previous skill: $Destination"
}

if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "Cannot find skill manifest: $manifestPath"
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ([string]::IsNullOrWhiteSpace($SkillsRoot)) {
    $hostFolder = switch ($Target) {
        "Codex" { ".codex" }
        "Antigravity" { ".gemini\config" }
        "Claude" { ".claude" }
        "Custom" { throw "Custom target requires -SkillsRoot." }
    }
    $SkillsRoot = Join-Path $HOME (Join-Path $hostFolder "skills")
}
if ($Target -ne "Codex" -and $Mode -eq "Junction") {
    throw "Non-Codex hosts require -Mode Copy for independent host adaptation."
}
$skillsRootPath = [System.IO.Path]::GetFullPath($SkillsRoot)
$backupRoot = Join-Path (Split-Path $skillsRootPath -Parent) "skill-backups\$(Get-Date -Format 'yyyyMMdd-HHmmss')"

New-Item -ItemType Directory -Path $skillsRootPath -Force | Out-Null

$installed = 0
$skipped = 0
$backedUp = 0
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
        throw "Skill name must be one safe path segment: $name"
    }
    if ($seenNames.ContainsKey($name)) {
        throw "Duplicate skill name in manifest: $name"
    }
    $seenNames[$name] = $true

    $source = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $skill.path))
    if (-not (Test-PathWithin -Candidate $source -Root $repoRoot)) {
        throw "Skill source escapes the repository: $source"
    }

    $destination = [System.IO.Path]::GetFullPath((Join-Path $skillsRootPath $name))
    if (-not (Test-PathWithin -Candidate $destination -Root $skillsRootPath)) {
        throw "Skill destination escapes the skills root: $destination"
    }
    if (
        $destination.Equals($source, $pathComparison) -or
        (Test-PathWithin -Candidate $destination -Root $source) -or
        (Test-PathWithin -Candidate $source -Root $destination)
    ) {
        throw "Skill source and destination overlap; refusing to install: $source -> $destination"
    }

    if (-not (Test-Path -LiteralPath (Join-Path $source "SKILL.md") -PathType Leaf)) {
        throw "Invalid skill source: $source"
    }

    $existing = Get-Item -LiteralPath $destination -Force -ErrorAction SilentlyContinue
    $alreadyLinked = $false
    $backupDestination = $null

    if ($existing) {
        $isReparsePoint = [bool](
            $existing.Attributes -band [System.IO.FileAttributes]::ReparsePoint
        )

        if ($isReparsePoint) {
            $targetProperty = $existing.PSObject.Properties["Target"]
            $target = if ($targetProperty) { @($targetProperty.Value)[0] } else { $null }

            if ($target) {
                $resolvedTarget = if ([System.IO.Path]::IsPathRooted([string]$target)) {
                    [System.IO.Path]::GetFullPath([string]$target)
                } else {
                    [System.IO.Path]::GetFullPath(
                        (Join-Path (Split-Path -Parent $destination) ([string]$target))
                    )
                }

                $alreadyLinked =
                    $resolvedTarget.TrimEnd("\") -eq $source.TrimEnd("\")
            }
        }

        if ($alreadyLinked) {
            Write-Host "Skipped: $name is already linked to this repository."
            $skipped += 1
            continue
        }

        if (-not $BackupExisting) {
            throw "Target already exists: $destination. Use -BackupExisting; the script will not overwrite silently."
        }

        $backupDestination = Join-Path $backupRoot $name
        if (-not $PSCmdlet.ShouldProcess(
            $destination,
            "Back up the existing skill to $backupDestination"
        )) {
            Write-Host "Skipped: backup for $name was not confirmed."
            $skipped += 1
            continue
        }

        New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
        Move-Item -LiteralPath $destination -Destination $backupDestination
        $backedUp += 1
        Write-Host "Backed up: $name -> $backupDestination"
    }

    try {
        if (-not $PSCmdlet.ShouldProcess(
            $destination,
            "Install $name from $source"
        )) {
            if ($backupDestination) {
                Restore-BackedUpSkill -Backup $backupDestination -Destination $destination
            }
            Write-Host "Skipped: install for $name was not confirmed."
            $skipped += 1
            continue
        }

        if ($Mode -eq "Junction") {
            if ($PSVersionTable.PSVersion.Major -ge 6 -and $PSVersionTable.Platform -ne "Win32NT") {
                throw "Junction mode is Windows-only; use -Mode Copy on other platforms."
            }

            New-Item -ItemType Junction -Path $destination -Target $source | Out-Null
        } else {
            Copy-Item -LiteralPath $source -Destination $destination -Recurse
            Get-ChildItem -LiteralPath $destination -Recurse -Force -ErrorAction SilentlyContinue | Where-Object {
                ($_.PSIsContainer -and $_.Name -eq "__pycache__") -or (-not $_.PSIsContainer -and $_.Extension -eq ".pyc")
            } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
            $rootLicense = Join-Path $repoRoot "LICENSE"
            if (Test-Path -LiteralPath $rootLicense -PathType Leaf) {
                Copy-Item -LiteralPath $rootLicense -Destination (Join-Path $destination "LICENSE") -Force
            }
        }

        if ($Mode -eq "Copy" -and $Target -ne "Codex") {
            $hostRoot = Split-Path $skillsRootPath -Parent
            $skillsForward = $skillsRootPath.Replace('\', '/')
            $hostForward = $hostRoot.Replace('\', '/')
            $utf8 = New-Object System.Text.UTF8Encoding($false)
            Get-ChildItem -LiteralPath $destination -Recurse -File | Where-Object {
                $_.Extension -in @(".md", ".py", ".yaml", ".json")
            } | ForEach-Object {
                $text = [System.IO.File]::ReadAllText($_.FullName)
                $text = $text.Replace('~/.codex/skills', $skillsForward)
                $text = $text.Replace('~/.codex', $hostForward)
                $text = $text.Replace('Path.home() / ".codex" / "skills"', ('Path("' + $skillsForward + '")'))
                $text = $text.Replace('Path.home() / ".codex"', ('Path("' + $hostForward + '")'))
                [System.IO.File]::WriteAllText($_.FullName, $text, $utf8)
            }
        }

        Write-Host "Installed: $name -> $destination"
        $installed += 1
    }
    catch {
        if ($backupDestination) {
            Restore-BackedUpSkill -Backup $backupDestination -Destination $destination
        }
        throw
    }
}

Write-Host ""
Write-Host "Complete: installed $installed, skipped $skipped, backed up $backedUp."

if ($InstallCommands) {
    $promptsDir = Join-Path $repoRoot (Join-Path "commands" "prompts")
    if (-not (Test-Path -LiteralPath $promptsDir -PathType Container)) {
        throw "Cannot find generated slash command prompts: $promptsDir. Run scripts/build_commands.py --write first."
    }

    $hostRoot = Split-Path $skillsRootPath -Parent
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $cmdInstalled = 0
    $cmdSkipped = 0
    $promptFiles = @(Get-ChildItem -LiteralPath $promptsDir -Filter "fe-*.md" -File | Sort-Object Name)
    if ($promptFiles.Count -eq 0) {
        throw "No slash command prompts found in: $promptsDir. Run scripts/build_commands.py --write first."
    }

    foreach ($promptFile in $promptFiles) {
        $cmdName = $promptFile.BaseName
        if ($Target -eq "Antigravity") {
            $cmdDir = [System.IO.Path]::GetFullPath((Join-Path $skillsRootPath $cmdName))
            if (-not (Test-PathWithin -Candidate $cmdDir -Root $skillsRootPath)) {
                throw "Command destination escapes the skills root: $cmdDir"
            }
            $cmdDest = Join-Path $cmdDir "SKILL.md"
            $conflictTarget = $cmdDir
        } else {
            $subFolder = if ($Target -eq "Codex") { "prompts" } else { "commands" }
            $cmdBaseDir = [System.IO.Path]::GetFullPath((Join-Path $hostRoot $subFolder))
            if (-not (Test-PathWithin -Candidate $cmdBaseDir -Root $hostRoot)) {
                throw "Command root escapes host root: $cmdBaseDir"
            }
            $cmdDest = [System.IO.Path]::GetFullPath((Join-Path $cmdBaseDir $promptFile.Name))
            $conflictTarget = $cmdDest
        }

        $cmdBackupDest = $null
        if (Test-Path -LiteralPath $conflictTarget) {
            if (-not $BackupExisting) {
                throw "Command target already exists: $conflictTarget. Use -BackupExisting; the script will not overwrite silently."
            }
            $cmdBackupDest = Join-Path (Join-Path $backupRoot "commands") (Split-Path $conflictTarget -Leaf)
            if (-not $PSCmdlet.ShouldProcess($conflictTarget, "Back up existing command to $cmdBackupDest")) {
                Write-Host "Skipped command: /$cmdName backup was not confirmed."
                $cmdSkipped += 1
                continue
            }
            New-Item -ItemType Directory -Path (Split-Path $cmdBackupDest -Parent) -Force | Out-Null
            Move-Item -LiteralPath $conflictTarget -Destination $cmdBackupDest
            $backedUp += 1
            Write-Host "Backed up command: /$cmdName -> $cmdBackupDest"
        }

        try {
            if (-not $PSCmdlet.ShouldProcess($cmdDest, "Install slash command /$cmdName")) {
                if ($cmdBackupDest) {
                    Restore-BackedUpSkill -Backup $cmdBackupDest -Destination $conflictTarget
                }
                Write-Host "Skipped command: /$cmdName install was not confirmed."
                $cmdSkipped += 1
                continue
            }

            New-Item -ItemType Directory -Path (Split-Path $cmdDest -Parent) -Force | Out-Null
            $text = [System.IO.File]::ReadAllText($promptFile.FullName, $utf8NoBom)
            if ($Target -ne "Codex") {
                $text = $text.Replace('~/.codex/skills', $skillsRootPath.Replace('\', '/'))
                $text = $text.Replace('~/.codex', $hostRoot.Replace('\', '/'))
            }
            [System.IO.File]::WriteAllText($cmdDest, $text, $utf8NoBom)
            Write-Host "Installed command: /$cmdName -> $cmdDest"
            $cmdInstalled += 1
        }
        catch {
            if ($cmdBackupDest) {
                Restore-BackedUpSkill -Backup $cmdBackupDest -Destination $conflictTarget
            }
            throw
        }
    }

    Write-Host "Commands: installed $cmdInstalled, skipped $cmdSkipped."
    Write-Host "Optional UserPromptSubmit hook: $(Join-Path $repoRoot (Join-Path 'scripts' 'zyntax_runtime_hook.py'))"
}

if ($backedUp -gt 0) {
    Write-Host "Backup location: $backupRoot"
}

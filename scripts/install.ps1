[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$SkillsRoot = (Join-Path $HOME ".codex\skills"),

    [ValidateSet("Junction", "Copy")]
    [string]$Mode = "Junction",

    [switch]$BackupExisting
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$manifestPath = Join-Path $repoRoot "skills.json"

if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "找不到 skill 清单：$manifestPath"
}

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$skillsRootPath = [System.IO.Path]::GetFullPath($SkillsRoot)
$backupRoot = Join-Path $HOME ".codex\skill-backups\$(Get-Date -Format 'yyyyMMdd-HHmmss')"

New-Item -ItemType Directory -Path $skillsRootPath -Force | Out-Null

$installed = 0
$skipped = 0
$backedUp = 0

foreach ($skill in $manifest.skills) {
    $source = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $skill.path))
    $destination = [System.IO.Path]::GetFullPath((Join-Path $skillsRootPath $skill.name))

    if (-not (Test-Path -LiteralPath (Join-Path $source "SKILL.md") -PathType Leaf)) {
        throw "Skill 源目录无效：$source"
    }

    $existing = Get-Item -LiteralPath $destination -Force -ErrorAction SilentlyContinue
    $alreadyLinked = $false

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
            Write-Host "跳过：$($skill.name) 已链接到当前仓库。"
            $skipped += 1
            continue
        }

        if (-not $BackupExisting) {
            throw "目标已存在：$destination。请检查后使用 -BackupExisting，脚本不会静默覆盖。"
        }

        $backupDestination = Join-Path $backupRoot $skill.name
        if (
            $PSCmdlet.ShouldProcess(
                $destination,
                "备份现有 Skill 到 $backupDestination"
            )
        ) {
            New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
            Move-Item -LiteralPath $destination -Destination $backupDestination
            $backedUp += 1
        }
    }

    if (
        $PSCmdlet.ShouldProcess(
            $destination,
            "从 $source 安装 $($skill.name)"
        )
    ) {
        if ($Mode -eq "Junction") {
            if ($PSVersionTable.Platform -and $PSVersionTable.Platform -ne "Win32NT") {
                throw "Junction 模式仅支持 Windows；其他平台请使用 -Mode Copy。"
            }

            New-Item -ItemType Junction -Path $destination -Target $source | Out-Null
        }
        else {
            Copy-Item -LiteralPath $source -Destination $destination -Recurse
        }

        Write-Host "安装：$($skill.name) -> $destination"
        $installed += 1
    }
}

Write-Host ""
Write-Host "完成：安装 $installed，跳过 $skipped，备份 $backedUp。"

if ($backedUp -gt 0) {
    Write-Host "备份位置：$backupRoot"
}

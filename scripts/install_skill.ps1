param(
  [ValidateSet('codex','claude')]
  [string]$Target = 'codex'
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$src = Join-Path $repo 'skills\idatafield-analysis'
if (-not (Test-Path $src)) { throw "未找到技能目录: $src" }
$base = if ($Target -eq 'codex') { Join-Path $HOME '.codex\skills' } else { Join-Path $HOME '.claude\skills' }
New-Item -ItemType Directory -Force -Path $base | Out-Null
$dst = Join-Path $base 'idatafield-analysis'
Copy-Item -Recurse -Force $src $dst
Write-Host "已安装 skill 到 $dst"
Write-Host "请重启智能体工具使技能生效。"

#!/usr/bin/env bash
set -euo pipefail
TARGET="${1:-codex}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO/skills/idatafield-analysis"
[ -d "$SRC" ] || { echo "未找到技能目录: $SRC" >&2; exit 1; }
case "$TARGET" in
  codex) BASE="$HOME/.codex/skills" ;;
  claude) BASE="$HOME/.claude/skills" ;;
  *) echo "用法: $0 [codex|claude]" >&2; exit 2 ;;
esac
mkdir -p "$BASE"
rm -rf "$BASE/idatafield-analysis"
cp -r "$SRC" "$BASE/idatafield-analysis"
echo "已安装 skill 到 $BASE/idatafield-analysis"
echo "请重启智能体工具使技能生效。"

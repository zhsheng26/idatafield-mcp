# idatafield-analysis 技能（独立安装）

本技能是**独立于 MCP 服务**的智能体指令文档，指导智能体组合 `idatafield` MCP 工具产出分析报告。
**MCP（工具）与 Skill（指令）分开安装**：先按项目根目录 README 接入 MCP，再按本文安装技能。

> 技能不随 PyPI 包发布，也不包含在 ModelScope 托管 MCP 中，仅用于本地智能体增强。

## 方式一：复制技能目录

### Codex
```bash
# macOS / Linux
mkdir -p ~/.codex/skills && cp -r skills/idatafield-analysis ~/.codex/skills/
```
```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
Copy-Item -Recurse -Force skills\idatafield-analysis "$HOME\.codex\skills\"
```

### Claude Code
```bash
mkdir -p ~/.claude/skills && cp -r skills/idatafield-analysis ~/.claude/skills/
```

### 其他智能体
把 `SKILL.md` 放入该智能体的技能/指令目录，或直接作为系统提示词附加。

## 方式二：一键脚本

```powershell
# Windows
.\scripts\install_skill.ps1 -Target codex    # 安装到 ~/.codex/skills
.\scripts\install_skill.ps1 -Target claude   # 安装到 ~/.claude/skills
```

```bash
# macOS / Linux
./scripts/install_skill.sh codex
./scripts/install_skill.sh claude
```

## 验证

1. 重启智能体工具。
2. 询问"分析星罗数场运营情况"，智能体应调用 `generate_operations_report` 或 `analyze_operations`。
3. 也可把 `SKILL.md` 正文直接贴入对话，作为临时提示词使用。

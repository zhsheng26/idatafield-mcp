# 安装示例

四个文件分别对应四种智能体宿主的 MCP 配置片段：

| 文件 | 宿主 | 放置位置 |
|---|---|---|
| `codex-config.toml` | Codex | 追加到 `~/.codex/config.toml` |
| `claude-code.mcp.json` | Claude Code | 项目根 `.mcp.json` 或 `claude mcp add-json` |
| `cursor.mcp.json` | Cursor | `~/.cursor/mcp.json`（全局）或项目 `.cursor/mcp.json` |
| `claude-desktop.json` | Claude Desktop | `claude_desktop_config.json`（设置→开发者→编辑配置） |

把 `D:\\Develop\\DataFieldAgent` 换成你的实际项目路径。凭据按需填写：可用 `IDATAFIELD_TOKEN`（二选一）或 `IDATAFIELD_USERNAME`/`IDATAFIELD_PASSWORD`；仅公开分析可删除 env 段。

技能安装：将 `../skills/idatafield-analysis/` 复制到 `~/.codex/skills/`（Codex）或 `~/.claude/skills/`（Claude Code）。

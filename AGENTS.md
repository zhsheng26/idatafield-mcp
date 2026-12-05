# idatafield-mcp · 项目协作规范

MCP Server：封装 www.idatafield.com（星罗数场·可信数据流通平台）的数据分析与运营报告。
配套 Skill 独立存放在 `skills/idatafield-analysis/SKILL.md`。

## 必须遵守

1. **发布流程固定**：除非用户明确要求不同做法，任何功能更新都按 `docs/RELEASE.md` 执行：
   版本升级 → 测试 → 构建校验 → 发布 PyPI → 验证 uvx → 推送 GitHub → 更新 ModelScope 托管 → 线上冒烟。
2. **版本单一来源**：只改 `src/idatafield_mcp/__init__.py` 的 `__version__`（hatchling 动态读取）。
3. **MCP 与 Skill 分离**：不要把 Skill 打包进 MCP/PyPI 包；更新 Skill 后手动复制到
   `~/.codex/skills/idatafield-analysis/SKILL.md`。
4. **测试门槛**：`uv run pytest -q` 必须全部通过，才能发布。
5. **元数据门槛**：`uvx twine check dist/*` 必须 PASSED，才能 `uv publish`。
6. **绝不提交密钥**：PyPI token、ModelScope 账号密码、托管 Remote URL 不得写入仓库或提交。
7. **托管实例需重建**：ModelScope「重置服务」不会更新包版本；更新版本必须
   「设置页编辑保存触发复检」→「删除旧部署」→「新建部署」。
8. **只读边界**：MCP 不提供下单、加入空间、发布等写操作。

## 常用命令

```bash
uv sync
uv run pytest -q
uv build
uvx twine check dist/*
uv publish                      # 需 UV_PUBLISH_TOKEN
uv run python scripts/smoke_live.py      # 本地公开数据冒烟
uv run python scripts/e2e_check.py       # 登录/维度/个人报告贯通
uv run python scripts/smoke_hosted.py    # 托管 Streamable HTTP 冒烟（需 .tools/remote_url.txt）
```

## 关键事实（截至 v0.6.2）

- PyPI 包：`idatafield-mcp`；GitHub：`zhsheng26/idatafield-mcp`。
- Git remote 必须走 SSH 443：`ssh://git@ssh.github.com:443/zhsheng26/idatafield-mcp.git`
  （github.com 直连常被阻断；push 失败时重试 3-4 次）。
- ModelScope 服务：`welooky/idatafield-mcp`；部署管理页：`https://www.modelscope.cn/my/mcpDeploy`。
- 当前工具数：**24**；`analyze_operations` / `generate_operations_report` 返回 `signals` 与 `risks`/`actions`。
- 分析维度 key：`overview,supply,providers,pricing,trend,spaces,scenes,demands`。
- Skill 安装位置：`C:\Users\zhangsheng\.codex\skills\idatafield-analysis\SKILL.md`。

## 详细步骤

见 [`docs/RELEASE.md`](docs/RELEASE.md)（含 ModelScope 重建、托管冒烟、故障排查）。

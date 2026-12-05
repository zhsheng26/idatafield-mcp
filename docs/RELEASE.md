# idatafield-mcp 发布与部署流程（v0.6.2 固化）

> 默认流程：版本升级 → 测试 → 构建校验 → 发布 PyPI → 验证 uvx → 推送 GitHub → 更新 ModelScope 托管 → 线上冒烟。
> 除非用户明确要求不同做法，否则按本清单执行。

## 0. 前置条件

- Python 3.12 + `uv`。
- `UV_PUBLISH_TOKEN`（PyPI token，来自环境或用户临时提供，**不得写入仓库**）。
- ModelScope 浏览器环境：
  - `playwright-core` 位于 `.tools/pw/node_modules`（缺失时 `npm install playwright-core`）。
  - 持久化配置 `.tools/edge-profile2`（已登录 `welooky`；账号密码由用户运行时提供，不落库）。
- 远端：`ssh://git@ssh.github.com:443/zhsheng26/idatafield-mcp.git`（github.com 直连常被阻断）。

## 1. 发布前检查

```bash
git status                 # 应干净或仅含本次改动
uv sync
uv run pytest -q           # 必须全部通过（当前 35 项）
```

- 若改了行为：同步更新 `README.md` 与 `skills/idatafield-analysis/SKILL.md`。
- 同步安装 Skill：
  ```powershell
  Copy-Item skills\idatafield-analysis\SKILL.md "$HOME\.codex\skills\idatafield-analysis\SKILL.md" -Force
  ```

## 2. 版本升级

- 只改一处：`src/idatafield_mcp/__init__.py` 的 `__version__`（帽子构建动态读取）。
- 遵循语义化版本：功能新增 +1 minor，修复 +1 patch。

## 3. 构建与校验

```bash
# 删除旧版本产物（按精确文件名，避免误删）
Remove-Item dist\idatafield_mcp-<旧版本>-py3-none-any.whl
Remove-Item dist\idatafield_mcp-<旧版本>.tar.gz
uv build
uvx twine check dist/*    # 必须 PASSED
```

## 4. 发布 PyPI 并验证

```powershell
$env:UV_PUBLISH_TOKEN = "<token>"
uv publish
```

验证：
```powershell
curl.exe -s https://pypi.org/pypi/idatafield-mcp/json   # version 应为新版本
```

用全新缓存模拟用户安装：
```powershell
$env:UV_CACHE_DIR = "$env:TEMP\uv_release_check"
uvx idatafield-mcp@latest
# initialize -> tools/list（当前应为 24 个）-> get_connection_status -> analyze_operations(sections="pricing,trend")
```

## 5. 提交与推送 GitHub

```powershell
git add -A
git commit -m "feat/fix/docs: ..."
$env:GIT_SSH_COMMAND="ssh -o StrictHostKeyChecking=no -o ConnectTimeout=25 -o ServerAliveInterval=10"
for ($i=1; $i -le 4; $i++) { git push origin main; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep -Seconds 5 }
```

- 推送报 `access rights` 多为网络波动，重试即可。
- 用 GitHub API 确认最新 commit：`https://api.github.com/repos/zhsheng26/idatafield-mcp/commits?per_page=1`。

## 6. 更新 ModelScope 托管实例（关键）

> **「重置服务」不会更新包版本**，只会重启当前实例。必须按以下顺序：

1. 打开设置页：`https://www.modelscope.cn/mcp/servers/welooky/idatafield-mcp/setting`
2. 点「编辑」→ 直接「保存」（不改内容）→ 等待 `部署检测中` → `可部署`。
   - 目的：让平台重新解析 `uvx idatafield-mcp@latest`，指向新版本。
3. 打开部署管理页：`https://www.modelscope.cn/my/mcpDeploy`
4. 找到 `welooky/idatafield-mcp/platform-pool` → 点「删除」→「确认删除」→ 列表清空。
5. 点「新建部署」→ 搜索 `idatafield` → 选择「星罗数场数据分析」→「下一步」。
6. 第二步保持「函数计算(FC) · 魔搭免费资源」→「立即部署」→ 等待 `部署成功`。
7. 回服务页点「连接」，复制 Remote URL（`https://mcp.api-inference.modelscope.cn/...`）。
   - 写入 `.tools/remote_url.txt`（已被 `.gitignore` 忽略）。
   - **该 URL 为敏感信息，禁止打印或外泄**；24 小时有效。

## 7. 线上冒烟（托管 Streamable HTTP）

```powershell
uv run python scripts/smoke_hosted.py
```

期望：
- `initialize` 成功（`idatafield 1.30.0`）
- 工具数 = **24**
- 新工具存在：`configure_credentials` / `logout` / `analyze_personal` / `generate_personal_report`
- `analyze_operations(sections="providers,pricing")` 仅返回对应维度
- `signals` 非空（v0.5.0+，含 conversion/providers/pricing/publishing/spaces/demand 等）
- `risks` / `actions` 非空；HTML 含目录及 `#risks`/`#actions`/`#notes` 锚点（v0.6.0+）
- `generate_operations_report(narrative=...)` 覆盖生效（自定义标题出现在 HTML 中）
- `concentration` 非空（v0.4.0+）
- `search_products` 总数约 372

若工具数或功能与最新版不符：说明部署复用了旧检测缓存，**重复第 6 步**（编辑保存复检 → 删除 → 重建）。

## 8. 收尾

- 关闭浏览器（`ctx.close()`）。
- 最终核验：PyPI 版本、GitHub commit、`uv run pytest -q`。
- 向用户汇报：版本、commit、托管状态、冒烟结果；**不要输出 Remote URL**。

## 9. 浏览器自动化备忘

- 用 Playwright Core + 本机 Edge（headless），持久化配置 `.tools/edge-profile2`。
- 登录表单在 iframe `passport.modelscope.cn/mini_login.htm`：
  - `#fm-login-id`、`#fm-login-password`、`#fm-agreement-checkbox`、`.fm-submit`。
- 滑块验证：把 `#nc_1_n1z` 拖到 `left=318`（轨道 360 − 手柄 42），松手后再点一次 `.fm-submit`。
- 页面弹层常拦截点击：用 `page.evaluate` 对目标元素 `dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}))`。
- 设置 `page.setDefaultTimeout(8000)`，避免单个动作 30s 超时导致 JS 内核重置。
- 侧边栏菜单用 `dispatchEvent` 触发更可靠（如 `MCP部署服务` → `/my/mcpDeploy`）。

## 10. 常见问题

| 现象 | 处理 |
|---|---|
| PyPI 上传 400 | 版本号重复，升版本后重试 |
| `twine check` 失败 | 检查 pyproject/README 编码与元数据 |
| push access rights | 网络波动，重试；确认 remote 为 SSH 443 |
| 托管工具仍是旧版 | 编辑保存复检 → 删除旧部署 → 新建部署 |
| 托管连接 401/无响应 | Remote URL 过期（24h），重新“连接”生成 |
| 个人工具提示 public 模式 | 未调用 `configure_credentials` 或登录失败 |
| 订单接口 500 | 账户未注册主体，属后端限制，如实说明 |

## 11. 快速核对表

- [ ] `__version__` 已升级
- [ ] `uv run pytest -q` 全绿
- [ ] `uvx twine check dist/*` PASSED
- [ ] PyPI 新版本可查
- [ ] `uvx idatafield-mcp@latest` 工具数与功能正确
- [ ] GitHub 最新 commit 已推送
- [ ] ModelScope 复检 → 删除 → 重建 → 部署成功
- [ ] 托管冒烟通过（24 工具/维度/集中度）
- [ ] Remote URL 未外泄
- [ ] Skill 已同步安装（如改动）

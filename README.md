# idatafield-mcp · 星罗数场数据分析 MCP Server

针对 [www.idatafield.com](https://www.idatafield.com/)（星罗数场·可信数据流通平台）的 **MCP 数据分析服务 + 智能体技能**。
封装平台公开门户数据与登录态个人数据，内置运营分析报告生成（离线 HTML 交互图表 + Excel），可安装到 Codex、Claude Code、Cursor、Claude Desktop 等支持 MCP 的智能体工具，也可托管部署到 ModelScope MCP 广场。

> 已托管至 ModelScope MCP 广场：https://www.modelscope.cn/mcp/servers/welooky/idatafield-mcp

## 服务配置（MCP Server Config）

STDIO 类型，使用 PyPI 包 `idatafield-mcp`，通过 `uvx` 运行。**默认不配置凭据，仅使用公开数据**（公开产品/空间/场景/需求检索 + 运营分析报告）：

```json
{
  "mcpServers": {
    "idatafield": {
      "command": "uvx",
      "args": ["idatafield-mcp@latest"]
    }
  }
}
```

如需**个人数据**（订单/用量/交易/账户），在 `env` 中任选一种配置即可自动启用（未配置则个人数据工具返回配置指引，公开分析不受影响）：

```json
{
  "mcpServers": {
    "idatafield": {
      "command": "uvx",
      "args": ["idatafield-mcp@latest"],
      "env": {
        "IDATAFIELD_TOKEN": "你的 access token（与账号密码二选一）"
      }
    }
  }
}
```

```json
{
  "mcpServers": {
    "idatafield": {
      "command": "uvx",
      "args": ["idatafield-mcp@latest"],
      "env": {
        "IDATAFIELD_USERNAME": "登录手机号/用户名",
        "IDATAFIELD_PASSWORD": "登录密码"
      }
    }
  }
}
```

### 认证与能力模式

| 配置 | 模式 | 可用能力 |
|---|---|---|
| 均不配置 | `public` | 全部公开数据工具 + 运营分析报告 |
| `IDATAFIELD_TOKEN` | `authenticated` | 公开数据 + 个人数据（直接使用 token） |
| `IDATAFIELD_USERNAME` + `IDATAFIELD_PASSWORD` | `authenticated` | 公开数据 + 个人数据（自动登录、token 缓存、过期重登） |

优先级：`IDATAFIELD_TOKEN` > `IDATAFIELD_USERNAME/PASSWORD` > 仅公开数据。
连接后可调用 `get_connection_status` 查看当前模式、认证来源与 token 过期时间。

## 功能特性

**公开数据（无需登录）**
- 数据产品检索/详情（370+ 产品，支持行业/供方/定价/数据主体/地域/时间/排序筛选）
- 数据空间列表与分类统计、应用场景、数据需求、数据资源、全局搜索、行业资讯

**登录态个人数据（配置账号密码后）**
- 个人资料、我的订单（申请/供应）、交易概览（本月/上月订单额、分成额、订单数）
- 用量明细、账户开票/支付信息、我加入/管理的空间、消息中心、需求响应

**分析与报告**
- `analyze_operations`：全量运营指标聚合（行业/供方/主体/定价分布、上架趋势、热度排行、空间生态、自动洞察）+ 结构化信号 `signals`（转化率、峰值月占比、供需比、零交易空间、CR3/HHI、付费占比等事实指标）
- `generate_operations_report`：生成**单文件离线 HTML 报告**（内联 ECharts 交互图表 + 响应式固定目录）+ **Excel 工作簿**（含原生图表）；可选 `narrative` 参数写入 Skill 组织的风险/行动文案
- `export_data`：任意实体导出 CSV/XLSX

## 工具清单（24 个）

| 类别 | 工具 |
|---|---|
| 连接管理 | `get_connection_status` `configure_credentials` `logout` |
| 公开数据 | `search_products` `get_product_detail` `list_data_spaces` `list_demands` `get_demand_detail` `list_scenes` `list_resources` `global_search` `list_news` |
| 个人数据（需登录） | `get_my_profile` `list_my_orders` `get_transaction_summary` `get_usage_details` `get_account_summary` `list_my_spaces` `get_my_messages` `analyze_personal` `generate_personal_report` |
| 分析报告 | `analyze_operations` `generate_operations_report` `export_data` |

## 交互式分析流程（配合 Skill）

1. **选范围**：询问用户分析哪些维度（供给/供方/定价/趋势/空间/场景/需求），映射为 `sections` 参数。
2. **问个人数据**：询问是否分析个人交易/用量；需要时引导用户提供 token（推荐）或账号密码。
3. **配凭据**：调用 `configure_credentials(token=...)` 或 `configure_credentials(username=..., password=...)`，**运行时生效、无需重启**。
4. **出报告**：先按 `signals` 组织 `narrative`，再 `generate_operations_report(sections=..., format="both", narrative=...)`；个人数据用 `generate_personal_report`。
5. **自检交付**：核对维度一致、数字准确、空数据如实说明，给出绝对路径 + 核心结论 + 报告内风险/行动建议。

## 报告风格

面向运营负责人/管理层的"运营体检"：结论先行、数据支撑、可执行。
固定结构：封面 → 目录（锚点跳转）→ KPI 概览 → 核心结论 → 分维度分析 → 风险与机会 → 行动建议 → 口径附录。
布局：大屏左侧目录 sticky 固定、右侧内容滚动；小屏目录在顶部、内容上下堆叠（响应式）。
风险/机会与行动建议由 MCP 基于 `signals` 生成，随 HTML/Excel 一并交付；Skill 负责对话中的提炼与补充。
视觉：深蓝/青色主色、白底卡片、克制留白；KPI 卡片 + 交互图表 + 表格；结构用环形图、趋势用折线、排名用横向条形。
文案：短句、数字化；每个判断有数据支撑；禁用无依据的"大幅/显著"；区分公开快照与真实交易数据。
供方竞争维度包含集中度指标（产品/访问 CR3、CR5、HHI）与头部供方明细（产品数/访问量/主行业/定价结构）。
详见 [`skills/idatafield-analysis/SKILL.md`](skills/idatafield-analysis/SKILL.md)。

## 快速开始（本地）

需要 [uv](https://docs.astral.sh/uv/)：

```bash
uvx idatafield-mcp@latest        # 直接从 PyPI 运行
# 或从源码
git clone https://github.com/zhsheng26/idatafield-mcp.git
cd idatafield-mcp && uv sync && uv run idatafield-mcp
```

任意 MCP 客户端使用上面的「服务配置」即可接入。

## 个人数据（需登录）

平台登录走 Keycloak SSO，支持**两种凭据方式**（任选其一）：

| 变量 | 说明 |
|---|---|
| `IDATAFIELD_TOKEN` | 直接注入 access token（最简单，失效需更新） |
| `IDATAFIELD_USERNAME` | 平台登录手机号/用户名（与 PASSWORD 配套，自动登录） |
| `IDATAFIELD_PASSWORD` | 登录密码 |
| `IDATAFIELD_CACHE_DIR` | 可选，token 缓存目录（默认 `~/.idatafield-mcp`） |

- 配置 `TOKEN`：直接使用，无需登录流程；token 过期且存在账号密码时会自动回退登录。
- 配置 `USERNAME+PASSWORD`：首次连接自动登录，token 缓存到本地，过期自动重登。
- 两种都配置时，`TOKEN` 优先。
- 获取 token：浏览器登录 www.idatafield.com 后，开发者工具 → Application → Session Storage → 键 `IDATA-token` 的值。

> 托管部署（如 ModelScope MCP 广场）为共享实例，**不要**写入个人凭据，保持公开数据模式；需要个人数据时请按上面的 `env` 自托管。

## 各智能体接入

- **Codex**：见 [`examples/codex-config.toml`](examples/codex-config.toml)
- **Claude Code**：见 [`examples/claude-code.mcp.json`](examples/claude-code.mcp.json)
- **Cursor**：见 [`examples/cursor.mcp.json`](examples/cursor.mcp.json)
- **Claude Desktop**：见 [`examples/claude-desktop.json`](examples/claude-desktop.json)

## 安装 Skill（独立于 MCP）

Skill 是给智能体的**指令文档**，与 MCP 服务**分开安装、独立使用**；不随 PyPI 包发布，也不包含在 ModelScope 托管服务中。

将 `skills/idatafield-analysis/` 复制到智能体技能目录：

```bash
# Codex
mkdir -p ~/.codex/skills && cp -r skills/idatafield-analysis ~/.codex/skills/
# Claude Code
mkdir -p ~/.claude/skills && cp -r skills/idatafield-analysis ~/.claude/skills/
```

Windows 一键脚本：`./scripts/install_skill.ps1 -Target codex`（或 `-Target claude`）；macOS/Linux：`./scripts/install_skill.sh codex`。
详见 [`skills/README.md`](skills/README.md)。

## 部署到 ModelScope MCP 广场

1. 本仓库根目录 README 已包含可被自动解析的 STDIO 服务配置（上文 `mcpServers` 块）。
2. 包已发布到 PyPI（`idatafield-mcp`），ModelScope 通过 `uvx` 下载安装并调用 `list_tools` 完成部署检测。
3. 在 [ModelScope MCP 创建页](https://modelscope.cn/mcp/servers/create) 填入本仓库地址 `https://github.com/zhsheng26/idatafield-mcp`，托管类型选「可托管部署」。
4. 检测通过后即获得 `可部署` / `hosted` 标签，社区用户可一键连接。

## 开发

```bash
uv sync
uv run pytest                    # 单元测试（35 项）
uv run python scripts/smoke_live.py   # 只读冒烟测试 + 生成样例报告
uv run python scripts/e2e_check.py    # 登录/维度/个人报告贯通测试
```

发布与托管部署流程见 [`docs/RELEASE.md`](docs/RELEASE.md)。

## 说明

- **只读**：不含下单、加入空间、发布等写操作。
- 公开接口已实测验证；个人数据接口需账号有相应业务数据方有内容。
- 托管环境下 `generate_operations_report` 生成的文件位于服务端容器内，社区用户建议以自托管方式获取报告文件；数据分析类工具（`analyze_operations`/检索类）在托管环境可直接使用。

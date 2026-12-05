---
name: idatafield-analysis
description: 分析星罗数场可信数据流通平台(www.idatafield.com)并生成运营报告。当用户要求分析 idatafield/星罗数场/可信数据流通平台的数据产品、数据空间、应用场景、数据需求、市场供给、供需匹配、平台运营情况，或分析其个人订单/用量/交易/收益，或生成相关运营分析报告时使用。会先询问分析范围、再询问是否分析个人数据并引导配置凭据，最后生成并自检报告。需配合 idatafield MCP 服务器。
---

# 星罗数场数据分析技能

面向平台运营负责人/管理层的"运营体检报告"生产流程。核心承诺：**先确认范围、再确认数据权限、最后生成并自检**，确保每次输出都可评估、可执行、不注水。

## 0. 开始前：读取连接状态

必须先调用 `get_connection_status`，确认：
- `mode=public`：仅公开数据可用；个人数据工具会返回配置指引。
- `mode=authenticated`：公开 + 个人数据均可用（`authSource` 为 token/password）。

## 1. 第一步：询问分析范围（必做）

向用户展示以下维度，请其选择（可多选），并给出推荐默认组合：

| 维度 key | 含义 | 建议 |
|---|---|---|
| `supply` | 产品供给结构（行业/主体/类型） | 推荐 |
| `providers` | 供方竞争与热门产品 | 推荐 |
| `pricing` | 定价模式（免费/付费/面议） | 推荐 |
| `trend` | 上架趋势与运营节奏 | 推荐 |
| `spaces` | 数据空间生态 | 可选 |
| `scenes` | 应用场景 | 可选 |
| `demands` | 数据需求与供需 | 可选 |

- `overview`（运营概览+核心洞察）始终包含，无需询问。
- 用户说"全面/都看"→ 全部 8 项；说"快速体检"→ 推荐组合 `supply,providers,pricing,trend`。
- 把选择结果拼接为 `sections` 参数（逗号分隔）。

**话术模板**：
> 我可以从这些方面分析：①供给结构 ②供方竞争 ③定价模式 ④上架趋势 ⑤数据空间 ⑥应用场景 ⑦数据需求。默认推荐 ①②③④ 的"快速体检"。您想分析哪些？（可多选，或说"全部"）

## 2. 第二步：询问是否分析个人数据（必做）

**话术模板**：
> 是否还需要分析您的个人数据？包括：交易概览（本月/上月订单额、分成额）、采购/供应订单、用量明细、开票/收款信息、加入的空间与消息。若需要，我会引导您把 token 或账号密码交给 MCP（仅用于登录，不会回显）。

分支处理：
- 用户说"不需要" → 直接进入第三步，仅公开数据。
- 用户说"需要"且 `mode=authenticated` → 直接进入第三步，并说明可分析的个人维度。
- 用户说"需要"且 `mode=public` → 请用户二选一提供凭据：
  - **token（推荐）**：浏览器登录 www.idatafield.com → 开发者工具 → Application → Session Storage → `IDATA-token`。
  - **账号+密码**：平台登录手机号/用户名 + 密码。
  - 收到后立即调用 `configure_credentials(token=...)` 或 `configure_credentials(username=..., password=...)`。
  - 返回 `ok=true` 才继续；`ok=false` 时说明原因（如密码错误/令牌失效），并询问是否改为仅公开分析。
  - 安全提示：凭据仅用于本次登录、不会在结果中回显；优先 token；本地自托管比托管实例更安全。
- 如用户中途反悔 → 调用 `logout` 恢复公开模式。

## 3. 第三步：确认输出

- 格式：`html` / `excel` / `both`（默认 both）。
- 报告标题（可选，默认"星罗数场可信数据流通平台 · 运营分析报告"）。
- 输出目录（可选，默认 `./reports/`）。
- 若选个人数据：说明个人报告与运营报告会分别生成。

## 4. 第四步：生成

- 运营报告：`generate_operations_report(sections="...", format="...", output_dir="...")`。
- 个人报告：`generate_personal_report(format="...", output_dir="...")`。
- 需要先看数字再写解读时：`analyze_operations(sections="...")` / `analyze_personal()`。
- `sections` 取值：`overview,supply,providers,pricing,trend,spaces,scenes,demands`（overview 始终包含）。
- **风险与行动由 Skill 组织后写入报告**：先根据 `signals` 拟好 `narrative`，再调用
  `generate_operations_report(..., narrative=json.dumps(narrative, ensure_ascii=False))`。
  不传 `narrative` 时，MCP 用默认规则生成兜底文案。

`narrative` 结构（风险 3-5 条、行动 3-5 条，数字必须来自 `signals`）：

```json
{
  "risks": [
    {"kind": "risk", "level": "高", "title": "流量转化偏低", "detail": "累计访问 3,718 次、使用 88 次，使用/访问比 2.4%……"},
    {"kind": "opportunity", "level": "机会", "title": "医疗健康是已验证的热点", "detail": "访问 TOP10 中 7 个属卫生行业……"}
  ],
  "actions": [
    {"priority": "P0", "title": "流量转化", "detail": "产品页增加样例预览与试用入口……"}
  ]
}
```

- HTML 会把 `narrative` 渲染为「风险与机会」「行动建议」章节，并纳入目录；Excel 同步生成两个工作表。
- `analyze_operations` 与 `generate_operations_report` 均返回 `signals`（结构化事实）以及基于信号生成的 `risks` / `actions`（风险与机会、行动建议）。
- 报告文件（HTML/Excel）包含：目录、KPI、核心结论、分维度图表、风险与机会、行动建议、口径附录；HTML 目录支持点击锚点跳转。

## 5. 第五步：交付与自检（必做）

交付内容：
1. 报告的**绝对路径**（HTML 浏览器打开看交互图表，Excel 供二次加工）。
2. **3-5 条核心结论**（每条带数字，来自 `insights`）。
3. **3-5 条风险与机会**（报告中 `risks` 即本 Skill 写入的 narrative，对话中给出摘要）。
4. **3-5 条行动建议**（报告中 `actions` 同上，含 P0/P1/P2 优先级）。
5. 数据截止时间与口径说明。

自检清单（逐项确认后再回复用户）：
- [ ] 报告文件存在且大小合理（HTML 含内联图表，通常 >800KB）。
- [ ] 报告中出现的章节与用户所选 `sections` 一致；未选维度不出现。
- [ ] KPI/结论中的数字与 `analyze_operations` 返回一致，无自造数据。
- [ ] 风险/建议中的数字均可在 `signals`（或 `insights`）中核对，无自造判断。
- [ ] HTML 含目录，且锚点可跳转到核心结论/风险与机会/行动建议/口径说明。
- [ ] 传入的 `narrative` 已写入 HTML（检查自定义标题出现），数字与 `signals` 一致。
- [ ] 大屏为左侧固定目录 + 右侧滚动内容，小屏为上下堆叠。
- [ ] 空数据（资讯/需求/个人订单）已如实说明，未编造。
- [ ] 区分"公开目录快照"与"真实交易数据"，未夸大。

## 6. 运营报告风格规范（网站运营分析报告应长这样）

**定位**：面向运营负责人/管理层的"运营体检报告"，结论先行，不是数据罗列。

**固定结构**：
1. 封面：标题、平台、数据截止时间、分析维度数。
2. 目录：锚点导航，可跳转到各章节。
3. 运营概览：9 项 KPI（产品/空间/资源/场景/需求/供方/行业/累计访问/平均访问）。
4. 核心结论：3-5 条，每条=结论+数字支撑。
5. 分维度分析：每个维度按"现状数据 → 结构/趋势 → 解读"展开。
6. 风险与机会：3-5 条，按风险优先，附数字支撑。
7. 行动建议：3-5 条，P0/P1/P2 排序，可执行。
8. 附录：口径说明（免费/付费/面议定义、访问量≠成交、数据快照时间）。

**视觉**：深蓝/青色主色、白底卡片、克制留白；KPI 卡片 + 交互图表 + 表格；结构占比用环形图、趋势用折线/面积图、排名用横向条形图。不堆砌花哨效果。
**布局**：大屏（>980px）左侧目录 sticky 固定、右侧内容滚动；小屏目录变为顶部横向标签、内容上下堆叠；滚动时目录高亮当前章节。

**文案**：短句、数字化、可执行；每个判断必须有数据支撑；禁用无依据的"大幅/显著/领先/爆发"；明确区分事实、推断与建议。

**数据口径**：
- 定价按平台 `isFree` 口径（免费/付费/面议），不要用简单价格判断。
- 访问量是累计 PV，不等于成交；需求样本少时注明"样本有限"。
- 报告注明抓取时间与数据来源（www.idatafield.com 公开门户）。

**信号 → 判断参考阈值**（MCP 按同一阈值生成 `risks`/`actions`；Skill 可调整措辞，不改数字）：

| 信号 | 参考判断 |
|---|---|
| `conversion.rate < 2.5%`（`<5%` 为中等） | 流量转化偏低 |
| `publishing.peakShare ≥ 40%` | 上架节奏集中 |
| `demand.total < 10` 或 `productsPerDemand ≥ 20` | 需求侧活跃度低（注明样本有限） |
| `spaces.zeroTradeShare ≥ 50%` | 空间冷热不均 |
| `providers.cr3Products ≥ 40%` 或 `hhiProducts ≥ 800` | 头部集中 |
| `pricing.paidShare ≥ 80%` 且 `freeShare ≤ 5%` | 商业化结构单一 |
| `hotProducts.healthCount / topN ≥ 50%` | 机会：医疗健康为已验证热点 |

阈值是运营参考线，不是硬结论；引用时以当次 `signals` 数字为准。

**各维度解读要点**：
- 供给结构：行业集中度（前三行业占比）、公共/企业/个人主体构成、数据集 vs 数据服务/模型。
- 供方竞争：产品 CR3/CR5、访问 CR3/CR5、HHI 集中度；头部供方的产品数/访问量/主行业/定价结构；热门产品及其行业与定价特征。
- 定价模式：商业化率（付费占比）、免费引流比例、面议比例。
- 上架趋势：峰值月份与运营节点、近期上架节奏。
- 数据空间：行业型/企业型占比、成员数与产品挂载量、交易数。
- 场景与需求：场景落地行业、需求数量与供需比、需求侧活跃度。

## 7. 工具速查（24 个）

**连接**：`get_connection_status`、`configure_credentials`、`logout`。
**公开数据**：`search_products`、`get_product_detail`、`list_data_spaces`、`list_demands`、`get_demand_detail`、`list_scenes`、`list_resources`、`global_search`、`list_news`。
**个人数据**：`get_my_profile`、`list_my_orders`、`get_transaction_summary`、`get_usage_details`、`get_account_summary`、`list_my_spaces`、`get_my_messages`、`analyze_personal`、`generate_personal_report`。
**分析与报告**：`analyze_operations`、`generate_operations_report`、`export_data`。

## 8. 常见场景配方

- **快速体检**：`sections=supply,providers,pricing,trend` + `generate_operations_report`。
- **供方竞争**：`sections=providers,pricing` + `analyze_operations`，再对头部供方 `search_products(provider=...)` 钻取。
- **供需匹配**：`list_demands` 取需求 → 对每条用 `search_products(industry=..., keyword=...)` 找供给 → 输出匹配表与缺口。
- **商业化评估**：`sections=pricing,providers,trend`，重点看付费占比、头部供方、上架节奏。
- **个人支出**：`configure_credentials` → `analyze_personal` / `generate_personal_report`。

## 9. 约束

- **只读**：不调用下单、加入空间、发布等写操作。
- **凭据安全**：不要在回复中回显 token/密码；优先 token；用完可 `logout`。
- **不编造**：接口 500/空数据如实说明（如个人订单接口对未注册主体账户可能返回 500）。
- **维度一致**：用户选了什么就分析什么，未选维度不要擅自加入报告。

---
name: idatafield-analysis
description: 分析星罗数场可信数据流通平台(www.idatafield.com)的数据并生成运营报告。当用户要求分析 idatafield/星罗数场/可信数据流通平台的数据产品、数据空间、应用场景、数据需求、市场供给、供需匹配、平台运营情况，或分析其个人订单/用量/交易/收益，或生成相关分析报告时使用。需配合 idatafield MCP 服务器。
---

# 星罗数场数据分析技能

指导智能体使用 `idatafield` MCP 服务器分析 www.idatafield.com（星罗数场·可信数据流通平台）数据，产出美观、易读、可用于运营评估的报告。

## 前置条件
- 已接入 `idatafield` MCP 服务器（见项目 README 的各宿主配置）。
- **先调用 `get_connection_status` 判断当前模式**：
  - `public`：仅公开数据可用；个人数据工具会返回配置指引。需要个人数据时，提示用户配置 `IDATAFIELD_TOKEN` 或 `IDATAFIELD_USERNAME`/`IDATAFIELD_PASSWORD` 后重启 MCP，不要反复重试。
  - `authenticated`：公开 + 个人数据均可用；`authSource` 表明来源（token/password/cached_token），`tokenExpiresAt` 为过期时间。

## 工具速查
**公开数据**：`search_products`(产品检索,支持行业/供方/定价/主体/地域/时间/排序)、`get_product_detail`、`list_data_spaces`(空间+分类统计)、`list_demands`/`get_demand_detail`、`list_scenes`、`list_resources`、`global_search`(混合搜索+各类总数)、`list_news`。
**连接状态**：`get_connection_status`(public/authenticated、认证来源、token 过期时间，不发起网络请求)。
**个人数据(需登录)**：`get_my_profile`、`list_my_orders`(flag=0买方/1卖方)、`get_transaction_summary`(本月/上月订单额/分成额/订单数)、`get_usage_details`、`get_account_summary`、`list_my_spaces`、`get_my_messages`。
**分析报告**：`analyze_operations`(全量运营指标+自动洞察)、`generate_operations_report`(生成 HTML/Excel 报告,format=html/excel/both)、`export_data`(导出 products/spaces/scenes/demands 为 csv/xlsx)。

## 关键枚举
- 产品类型 product_type：`01`数据集 / `02`数据服务/模型
- 数据主体 data_subject：`01`个人信息 / `02`企业数据 / `03`公共数据
- 定价 is_free：`true`免费 / `false`付费 / `negotiable`面议
- 空间类型 space_type：`1`企业 / `2`行业 / `3`城市 / `4`个人 / `5`跨境
- 排序 sort_by：`visit`访问量 / `publish`上架时间

## 标准工作流

### A. 平台运营评估（最常用）
1. 调 `generate_operations_report(format="both")` 一次性生成 HTML+Excel 报告，返回文件绝对路径。
2. 用返回的 `overview` 与 `insights` 向用户口头总结核心结论（规模、行业集中度、定价商业化率、上架节奏、热度、供需比）。
3. 把 HTML 文件路径给用户（可浏览器打开，交互图表）；Excel 供二次加工。
4. 如需深入某维度，再调 `analyze_operations` 取 JSON 自行解读，或 `search_products` 按条件钻取。

### B. 市场供给 / 供方竞争分析
1. `analyze_operations` 取 byIndustry / byProvider / byPricing / topByVisits。
2. 针对重点供方或行业用 `search_products(provider=..., sort_by="visit")` 钻取明细。
3. 归纳：头部供方份额、行业供给缺口、热门产品特征、定价策略。

### C. 供需匹配分析
1. `list_demands` 取全部需求（行业/地区/预算/应用场景）。
2. 对每条需求用 `search_products(industry=..., keyword=...)` 找候选供给。
3. 输出匹配表：需求 → 候选产品（供方/定价/访问量）→ 匹配度评述；指出无供给的需求缺口。

### D. 个人交易 / 支出分析（需登录）
1. `get_my_profile` 确认身份；`get_transaction_summary`(record_type=2买方/1卖方) 取本月/上月交易概览。
2. `list_my_orders`(flag=0/1) 取订单明细；`get_usage_details` 取用量。
3. 归纳：支出/收益趋势、主要交易对手、高频用量产品。注意：新注册或未注册主体的账户可能无订单数据，部分接口返回错误属正常，如实说明。

## 输出规范
- 默认中文输出；报告注明数据抓取时间（工具返回 generatedAt）。
- 引用具体数字（产品数、访问量、占比）支撑结论，避免空泛。
- 运营评估优先用 `generate_operations_report` 的成品报告，而非手工拼凑。
- 给出文件路径时用**绝对路径**；HTML 报告可提示用户浏览器打开查看交互图表。
- 只读分析：不调用任何下单/加入空间/发布类操作（本 MCP 也不提供）。

## 注意
- 公开接口偶发 `code=500 系统异常`，工具会自动重试一次；仍失败则稍后再试或缩小查询。
- 数据为平台公开门户实时数据，规模随运营变化（当前约 372 产品 / 13 空间 / 53 场景）。
- 个人订单接口对"未注册主体信息"账户可能返回 500，属后端限制，向用户说明即可。

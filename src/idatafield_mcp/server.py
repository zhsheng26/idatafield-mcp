"""FastMCP 服务器：注册公开数据、个人数据、分析报告工具。"""
from __future__ import annotations

import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from . import account, analysis, catalog, personal
from .client import ApiClient, ApiError
from .auth import AuthManager
from .report import (build_excel_report, build_html_report,
                     build_personal_excel_report, build_personal_html_report)

mcp = FastMCP(
    "idatafield",
    instructions=(
        "星罗数场可信数据流通平台(www.idatafield.com)数据分析工具集。"
        "公开数据工具无需登录；个人数据工具需配置 IDATAFIELD_TOKEN 或 "
        "IDATAFIELD_USERNAME/IDATAFIELD_PASSWORD（未配置时个人数据工具返回配置指引，公开分析不受影响）。"
        "可用 get_connection_status 查看当前连接模式。"
        "analyze_operations 产出运营指标，generate_operations_report 生成美观 HTML/Excel 报告。"
        "所有工具只读。"),
)

_auth = AuthManager()
_client = ApiClient(_auth)


def _err(e: Exception) -> dict:
    return {"error": str(e)}


def _report_dir(output_dir: str | None) -> Path:
    return Path(output_dir) if output_dir else Path.cwd() / "reports"


# ---------------- 公开数据工具 ----------------
@mcp.tool()
def search_products(keyword: str = "", product_type: str = "", industry: str = "",
                    is_free: str = "", data_subject: str = "", provider: str = "",
                    region: str = "", start_time: str = "", end_time: str = "",
                    sort_by: str = "", order: str = "DESC",
                    page: int = 1, page_size: int = 20) -> dict:
    """检索平台公开数据产品。product_type: 01数据集/02数据服务; data_subject: 01个人/02企业/03公共;
    is_free: true免费/false付费/negotiable面议; sort_by: visit访问量/publish上架时间。"""
    try:
        return catalog.search_products(
            _client, keyword=keyword, product_type=product_type, industry=industry,
            is_free=is_free, data_subject=data_subject, provider=provider, region=region,
            start_time=start_time, end_time=end_time, sort_by=sort_by, order=order,
            page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_product_detail(product_id: str) -> dict:
    """获取数据产品详情（含定价 measures、供方、所属空间、完整描述）。product_id 为产品 productId。"""
    try:
        return catalog.get_product_detail(_client, product_id)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_data_spaces(keyword: str = "", space_type: str = "",
                     page: int = 1, page_size: int = 20) -> dict:
    """列出数据空间及分类统计。space_type: 1企业/2行业/3城市/4个人/5跨境。返回含成员数/产品数/交易数。"""
    try:
        return catalog.list_spaces(_client, keyword=keyword, space_type=space_type,
                                   page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_demands(keyword: str = "", page: int = 1, page_size: int = 20) -> dict:
    """列出数据需求大厅的需求（含行业、地区、预算、应用场景）。"""
    try:
        return catalog.list_demands(_client, keyword=keyword, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_demand_detail(demand_id: str) -> dict:
    """获取数据需求详情。"""
    try:
        return catalog.get_demand_detail(_client, demand_id)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_scenes(space_id: str = "", page: int = 1, page_size: int = 20) -> dict:
    """列出应用场景（含行业、所属空间、访问量）。可按 space_id 过滤。"""
    try:
        return catalog.list_scenes(_client, space_id=space_id, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_resources(keyword: str = "", page: int = 1, page_size: int = 20) -> dict:
    """列出公开数据资源。"""
    try:
        return catalog.list_resources(_client, keyword=keyword, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def global_search(keyword: str = "", page: int = 1, page_size: int = 20) -> dict:
    """全局搜索（产品/空间/资源/需求/场景混合），并返回各类实体总数。"""
    try:
        return catalog.global_search(_client, keyword=keyword, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_news(keyword: str = "", page: int = 1, page_size: int = 20) -> dict:
    """列出行业资讯。"""
    try:
        return catalog.list_news(_client, keyword=keyword, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


# ---------------- 登录态个人数据工具 ----------------
@mcp.tool()
def get_my_profile() -> dict:
    """获取当前登录用户个人资料（需配置账号密码）。"""
    try:
        return account.get_profile(_client)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_my_orders(flag: int = 0, product_name: str = "", provider: str = "",
                   start_time: str = "", end_time: str = "",
                   page: int = 1, page_size: int = 20) -> dict:
    """我的数据产品订单。flag=0 我申请的(买方)/1 我供应的(卖方)。需登录。"""
    try:
        return account.list_orders(_client, flag=flag, product_name=product_name,
                                   provider=provider, start_time=start_time,
                                   end_time=end_time, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_transaction_summary(record_type: int = 2, type_: int = 1) -> dict:
    """交易概览：本月/上月订单金额、分成金额、订单数、成功订单数。record_type=2买方/1卖方。需登录。"""
    try:
        return account.transaction_summary(_client, record_type=record_type, type_=type_)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_usage_details(product_name: str = "", page: int = 1, page_size: int = 20) -> dict:
    """我的数据产品用量明细。需登录。"""
    try:
        return account.usage_details(_client, product_name=product_name, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_account_summary() -> dict:
    """账户开票抬头与支付/收款账户信息。需登录。"""
    try:
        return account.account_summary(_client)
    except Exception as e:
        return _err(e)


@mcp.tool()
def list_my_spaces(managed: bool = False, page: int = 1, page_size: int = 20) -> dict:
    """我加入(managed=False)或我管理(managed=True)的数据空间。需登录。"""
    try:
        return account.my_spaces(_client, managed=managed, page=page, page_size=page_size)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_my_messages() -> dict:
    """我的消息中心。需登录。"""
    try:
        return account.my_messages(_client)
    except Exception as e:
        return _err(e)


@mcp.tool()
def get_connection_status() -> dict:
    """查看当前连接模式：authenticated(个人数据+公开数据) 或 public(仅公开数据)。
    返回认证来源(token/password/none)、token 过期时间及可用能力说明。不发起网络请求。"""
    return _auth.status()


@mcp.tool()
def configure_credentials(token: str = "", username: str = "", password: str = "") -> dict:
    """运行时配置登录凭据以启用个人数据，无需重启 MCP。
    二选一：传入 token；或同时传入 username 与 password。
    凭据不会回显；成功后校验身份并返回连接状态，失败则回滚为公开模式。"""
    if not token and not (username and password):
        return {"ok": False, "error": "请提供 token，或同时提供 username 与 password。"}
    if token:
        _auth.set_token(token)
    else:
        _auth.set_password(username, password)
    try:
        prof = account.get_profile(_client)
        st = _auth.status()
        return {"ok": True, "mode": st["mode"], "authSource": st["authSource"],
                "username": st["username"], "tokenExpiresAt": st["tokenExpiresAt"],
                "user": {"userName": prof.get("userName"), "id": prof.get("id")}}
    except Exception as e:
        _auth.clear()
        return {"ok": False, "error": str(e),
                "hint": "凭据无效或登录失败，已恢复公开数据模式。"}


@mcp.tool()
def logout() -> dict:
    """清除运行时凭据与本地 token 缓存，恢复公开数据模式。"""
    _auth.clear()
    return {"ok": True, **_auth.status()}


# ---------------- 分析与报告工具 ----------------
@mcp.tool()
def analyze_personal() -> dict:
    """个人数据运营分析（需已登录）：交易概览、订单（采购/供应）、用量、账户与空间、
    消息及自动洞察。未登录请先调用 configure_credentials。"""
    try:
        return personal.build_personal_analysis(_client)
    except Exception as e:
        return _err(e)


@mcp.tool()
def generate_personal_report(output_dir: str = "", format: str = "both") -> dict:
    """生成个人账户数据分析报告（需已登录）。format: html/excel/both。
    输出离线 HTML 与/或 Excel，返回文件绝对路径与账户洞察。"""
    try:
        a = personal.build_personal_analysis(_client)
        d = _report_dir(output_dir)
        stamp = a["generatedAt"].replace(":", "").replace(" ", "_").replace("-", "")
        result = {"outputDir": str(d.resolve()), "files": []}
        if format in ("html", "both"):
            p = build_personal_html_report(a, d / f"idatafield_personal_{stamp}.html")
            result["files"].append(str(p.resolve()))
        if format in ("excel", "both"):
            p = build_personal_excel_report(a, d / f"idatafield_personal_{stamp}.xlsx")
            result["files"].append(str(p.resolve()))
        result["metrics"] = a["metrics"]
        result["insights"] = a["insights"]
        return result
    except Exception as e:
        return _err(e)


@mcp.tool()
def analyze_operations(top_n: int = 10, sections: str = "") -> dict:
    """运营分析（可按维度选择）。sections 为逗号分隔：
    overview,supply,providers,pricing,trend,spaces,scenes,demands；
    留空=全部。overview 始终包含。"""
    try:
        return analysis.build_operations_analysis(_client, top_n=top_n, sections=sections)
    except Exception as e:
        return _err(e)


@mcp.tool()
def generate_operations_report(output_dir: str = "", format: str = "both",
                               top_n: int = 10, sections: str = "", narrative: str = "") -> dict:
    """生成运营分析报告（可按维度选择）。format: html/excel/both；
    sections 为逗号分隔的维度（overview,supply,providers,pricing,trend,spaces,scenes,demands），
    留空=全部。narrative 可选：Skill 组织的风险/行动文案 JSON（覆盖默认规则），
    会写入 HTML 与 Excel。返回文件路径、核心洞察、signals、risks、actions。"""
    try:
        a = analysis.build_operations_analysis(_client, top_n=top_n, sections=sections)
        a = analysis.apply_narrative(a, narrative)
        d = _report_dir(output_dir)
        stamp = a["generatedAt"].replace(":", "").replace(" ", "_").replace("-", "")
        result = {"outputDir": str(d.resolve()), "files": []}
        if format in ("html", "both"):
            p = build_html_report(a, d / f"idatafield_operations_{stamp}.html")
            result["files"].append(str(p.resolve()))
        if format in ("excel", "both"):
            p = build_excel_report(a, d / f"idatafield_operations_{stamp}.xlsx")
            result["files"].append(str(p.resolve()))
        result["overview"] = a["overview"]
        result["insights"] = a["insights"]
        result["signals"] = a.get("signals") or {}
        result["risks"] = a.get("risks") or []
        result["actions"] = a.get("actions") or []
        return result
    except Exception as e:
        return _err(e)


@mcp.tool()
def export_data(entity: str = "products", output_dir: str = "",
                format: str = "csv") -> dict:
    """导出公开实体数据。entity: products/spaces/scenes/demands。format: csv/xlsx。返回文件路径。"""
    try:
        import pandas as pd
        if entity == "products":
            rows = [catalog.normalize_product(p) for p in catalog.fetch_all_products(_client)]
        elif entity == "spaces":
            rows = catalog.fetch_all_spaces(_client)
        elif entity == "scenes":
            rows = catalog.fetch_all_scenes(_client)
        elif entity == "demands":
            rows = catalog.list_demands(_client, page_size=200)["records"]
        else:
            return {"error": f"未知实体 {entity}，可选 products/spaces/scenes/demands"}
        d = _report_dir(output_dir)
        d.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(rows)
        # 列表字段转字符串便于导出
        for col in df.columns:
            df[col] = df[col].apply(lambda v: "|".join(map(str, v)) if isinstance(v, list) else v)
        path = d / f"idatafield_{entity}.{ 'xlsx' if format=='xlsx' else 'csv'}"
        if format == "xlsx":
            df.to_excel(path, index=False)
        else:
            df.to_csv(path, index=False, encoding="utf-8-sig")
        return {"file": str(path.resolve()), "rows": len(rows)}
    except Exception as e:
        return _err(e)


def main():
    import logging
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()


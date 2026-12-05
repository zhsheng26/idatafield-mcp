"""运营分析报告生成：单文件离线 HTML（内联 ECharts）+ Excel 工作簿。"""
from __future__ import annotations

import json
from pathlib import Path

from .html_template import render_html
from .personal_template import render_personal_html

ASSETS = Path(__file__).parent / "assets"


def _echarts_js() -> str:
    p = ASSETS / "echarts.min.js"
    if p.exists():
        return p.read_text(encoding="utf-8")
    return ""


def build_html_report(analysis: dict, out_path: str | Path,
                      title: str = "星罗数场可信数据流通平台 · 运营分析报告") -> Path:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    html = render_html(analysis, title, _echarts_js())
    out.write_text(html, encoding="utf-8")
    return out


def build_excel_report(analysis: dict, out_path: str | Path) -> Path:
    import pandas as pd
    from openpyxl.chart import BarChart, LineChart, PieChart, Reference
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    ov = analysis.get("overview") or {}
    p = analysis.get("products") or {}
    secs = analysis.get("sections") or []

    sheets = {}
    if ov:
        overview_rows = [
            ("数据产品总数", ov.get("productTotal")), ("数据空间总数", ov.get("spaceTotal")),
            ("数据资源总数", ov.get("resourceTotal")),
            ("应用场景总数", ov.get("sceneTotal")), ("数据需求总数", ov.get("demandTotal")),
            ("供方主体数", ov.get("providerCount")), ("覆盖行业数", ov.get("industryCount")),
            ("产品累计访问量", ov.get("totalVisits")), ("产品累计使用量", ov.get("totalUses")),
            ("平均访问量/产品", p.get("avgVisits")),
            ("报告生成时间", analysis.get("generatedAt")),
        ]
        sheets["运营概览"] = pd.DataFrame(overview_rows, columns=["指标", "数值"])
    if "supply" in secs:
        sheets["行业分布"] = pd.DataFrame(p.get("byIndustry") or [])
        sheets["数据主体分布"] = pd.DataFrame(p.get("bySubject") or [])
        sheets["产品类型分布"] = pd.DataFrame(p.get("byType") or [])
    if "providers" in secs:
        sheets["供方分布"] = pd.DataFrame(p.get("byProvider") or [])
        sheets["热门产品TOP"] = pd.DataFrame(p.get("topByVisits") or [])
        stats = p.get("providerStats") or []
        if stats:
            sheets["供方明细"] = pd.DataFrame([{
                "供方": x["name"], "产品数": x["products"], "累计访问": x["visits"],
                "平均访问": x["avgVisits"], "主行业": x["topIndustry"],
                "定价结构": " / ".join(f"{k}{v}" for k, v in (x.get("pricing") or {}).items() if v),
            } for x in stats])
        conc = p.get("concentration") or {}
        if conc:
            sheets["供方集中度"] = pd.DataFrame(
                [{"指标": k, "数值": v} for k, v in conc.items()])
    if "pricing" in secs:
        sheets["定价模式分布"] = pd.DataFrame(p.get("byPricing") or [])
    if "trend" in secs:
        sheets["上架趋势"] = pd.DataFrame(p.get("publishTrend") or [])
    if "spaces" in secs:
        sheets["数据空间"] = pd.DataFrame((analysis.get("spaces") or {}).get("topByProducts") or [])
        sheets["空间类型分布"] = pd.DataFrame((analysis.get("spaces") or {}).get("byType") or [])
    if "scenes" in secs:
        sheets["场景行业分布"] = pd.DataFrame((analysis.get("scenes") or {}).get("byIndustry") or [])
        sheets["热门场景TOP"] = pd.DataFrame((analysis.get("scenes") or {}).get("topByVisits") or [])
    if "demands" in secs:
        sheets["数据需求"] = pd.DataFrame(analysis.get("demands") or [])
    sig = analysis.get("signals") or {}
    if sig:
        label_map = {
            "conversion": "流量转化", "industry": "行业供给", "providers": "供方集中度",
            "pricing": "定价结构", "publishing": "上架节奏", "spaces": "空间生态",
            "demand": "需求侧", "hotProducts": "热门产品",
        }
        rows = []
        for group, vals in sig.items():
            for k, v in vals.items():
                if isinstance(v, dict):
                    v = json.dumps(v, ensure_ascii=False)
                rows.append({"维度": label_map.get(group, group), "指标": k, "数值": v})
        sheets["运营信号"] = pd.DataFrame(rows)
    if analysis.get("risks"):
        sheets["风险与机会"] = pd.DataFrame([{
            "类型": "机会" if x.get("kind") == "opportunity" else "风险",
            "级别": x.get("level", ""), "标题": x.get("title", ""),
            "说明": x.get("detail", ""),
        } for x in analysis["risks"]])
    if analysis.get("actions"):
        sheets["行动建议"] = pd.DataFrame([{
            "优先级": x.get("priority", ""), "方向": x.get("title", ""),
            "建议动作": x.get("detail", ""),
        } for x in analysis["actions"]])
    if analysis.get("insights"):
        sheets["运营洞察"] = pd.DataFrame({"洞察": analysis["insights"]})
    if not sheets:
        sheets["说明"] = pd.DataFrame({"说明": ["所选维度无数据"]})

    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        for name, df in sheets.items():
            if df.empty:
                df = pd.DataFrame({"说明": ["暂无数据"]})
            df.to_excel(writer, sheet_name=name[:31], index=False)
        wb = writer.book
        header_fill = PatternFill("solid", fgColor="1F4E79")
        header_font = Font(color="FFFFFF", bold=True)
        for ws in wb.worksheets:
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col in ws.columns:
                width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
                ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(width + 4, 10), 60)
            ws.freeze_panes = "A2"

        def add_chart(sheet, kind, title, anchor="D2"):
            if sheet not in wb.sheetnames:
                return
            ws = wb[sheet]
            if ws.max_row <= 1:
                return
            cls = {"bar": BarChart, "line": LineChart, "pie": PieChart}[kind]
            chart = cls(); chart.title = title; chart.height = 9; chart.width = 20 if kind != "pie" else 14
            data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
            cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
            chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
            ws.add_chart(chart, anchor)

        add_chart("行业分布", "bar", "数据产品行业分布")
        add_chart("上架趋势", "line", "产品上架月度趋势")
        add_chart("定价模式分布", "pie", "定价模式占比")
        add_chart("空间类型分布", "pie", "数据空间类型占比")
    return out


def build_personal_html_report(a: dict, out_path: str | Path,
                               title: str = "星罗数场 · 个人账户数据分析报告") -> Path:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_personal_html(a, title, _echarts_js()), encoding="utf-8")
    return out


def build_personal_excel_report(a: dict, out_path: str | Path) -> Path:
    import pandas as pd
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    m = a.get("metrics") or {}
    tx = a.get("transaction") or {}
    cur = tx.get("currentMonth") or {}
    last = tx.get("lastMonth") or {}
    overview = [
        ("本月订单额", m.get("orderAmountThisMonth")), ("上月订单额", m.get("orderAmountLastMonth")),
        ("本月分成额", m.get("shareAmountThisMonth")), ("上月分成额", m.get("shareAmountLastMonth")),
        ("本月订单数", cur.get("orderCount")), ("本月成功订单数", cur.get("orderSuccessCount")),
        ("采购订单数", m.get("buyOrderCount")), ("供应订单数", m.get("sellOrderCount")),
        ("用量记录数", m.get("usageRecordCount")), ("已加入空间", m.get("joinedSpaceCount")),
        ("已管理空间", m.get("managedSpaceCount")), ("消息数", m.get("messageCount")),
        ("报告生成时间", a.get("generatedAt")),
    ]
    sheets = {
        "个人概览": pd.DataFrame(overview, columns=["指标", "数值"]),
        "交易概览": pd.DataFrame([
            {"月份": "本月", "订单额": cur.get("orderAmount"), "分成额": cur.get("shareAmount")},
            {"月份": "上月", "订单额": last.get("orderAmount"), "分成额": last.get("shareAmount")},
        ]),
        "采购订单": pd.DataFrame((a.get("orders", {}).get("buy", {}).get("records") or [])),
        "供应订单": pd.DataFrame((a.get("orders", {}).get("sell", {}).get("records") or [])),
        "用量明细": pd.DataFrame((a.get("usage", {}).get("records") or [])),
        "账户洞察": pd.DataFrame({"洞察": a.get("insights") or []}),
    }
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        for name, df in sheets.items():
            if df.empty:
                df = pd.DataFrame({"说明": ["暂无数据"]})
            df.to_excel(writer, sheet_name=name[:31], index=False)
        wb = writer.book
        fill = PatternFill("solid", fgColor="0F766E")
        font = Font(color="FFFFFF", bold=True)
        for ws in wb.worksheets:
            for cell in ws[1]:
                cell.fill = fill; cell.font = font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col in ws.columns:
                width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
                ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(width + 4, 10), 60)
            ws.freeze_panes = "A2"
    return out

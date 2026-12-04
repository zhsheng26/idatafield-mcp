"""运营分析报告生成：单文件离线 HTML（内联 ECharts）+ Excel 工作簿。"""
from __future__ import annotations

import json
from pathlib import Path

from .html_template import render_html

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
    ov = analysis["overview"]
    p = analysis["products"]

    overview_rows = [
        ("数据产品总数", ov["productTotal"]), ("数据空间总数", ov["spaceTotal"]),
        ("应用场景总数", ov["sceneTotal"]), ("数据需求总数", ov["demandTotal"]),
        ("供方主体数", ov["providerCount"]), ("覆盖行业数", ov["industryCount"]),
        ("产品累计访问量", ov["totalVisits"]), ("产品累计使用量", ov["totalUses"]),
        ("平均访问量/产品", p["avgVisits"]),
        ("报告生成时间", analysis["generatedAt"]),
    ]
    sheets = {
        "运营概览": pd.DataFrame(overview_rows, columns=["指标", "数值"]),
        "行业分布": pd.DataFrame(p["byIndustry"]),
        "供方分布": pd.DataFrame(p["byProvider"]),
        "数据主体分布": pd.DataFrame(p["bySubject"]),
        "定价模式分布": pd.DataFrame(p["byPricing"]),
        "产品类型分布": pd.DataFrame(p["byType"]),
        "上架趋势": pd.DataFrame(p["publishTrend"]),
        "热门产品TOP": pd.DataFrame(p["topByVisits"]),
        "数据空间": pd.DataFrame(analysis["spaces"]["topByProducts"]),
        "空间类型分布": pd.DataFrame(analysis["spaces"]["byType"]),
        "场景行业分布": pd.DataFrame(analysis["scenes"]["byIndustry"]),
        "热门场景TOP": pd.DataFrame(analysis["scenes"]["topByVisits"]),
        "数据需求": pd.DataFrame(analysis["demands"]),
        "运营洞察": pd.DataFrame({"洞察": analysis["insights"]}),
    }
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
        # 行业分布柱状图
        ws = wb["行业分布"]
        if ws.max_row > 1:
            chart = BarChart(); chart.title = "数据产品行业分布"; chart.height = 9; chart.width = 20
            data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
            cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
            chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
            ws.add_chart(chart, "D2")
        # 上架趋势折线图
        ws = wb["上架趋势"]
        if ws.max_row > 1:
            chart = LineChart(); chart.title = "产品上架月度趋势"; chart.height = 9; chart.width = 20
            data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
            cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
            chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
            ws.add_chart(chart, "D2")
        # 定价饼图
        ws = wb["定价模式分布"]
        if ws.max_row > 1:
            chart = PieChart(); chart.title = "定价模式占比"; chart.height = 9; chart.width = 14
            data = Reference(ws, min_col=2, min_row=1, max_row=ws.max_row)
            cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
            chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
            ws.add_chart(chart, "D2")
    return out

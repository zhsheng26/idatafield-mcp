import pytest
from pathlib import Path
from idatafield_mcp import analysis, catalog
from idatafield_mcp.report import build_html_report, build_excel_report


@pytest.fixture
def ana(monkeypatch, sample_products, sample_spaces, sample_scenes):
    monkeypatch.setattr(catalog, "fetch_all_products", lambda c: sample_products)
    monkeypatch.setattr(catalog, "fetch_all_spaces", lambda c: sample_spaces)
    monkeypatch.setattr(catalog, "fetch_all_scenes", lambda c: sample_scenes)
    monkeypatch.setattr(catalog, "global_search", lambda c, **k: {"resourceCount": "5"})
    monkeypatch.setattr(catalog, "list_demands", lambda c, **k: {"records": []})
    return analysis.build_operations_analysis(client=None)


def test_html_report(ana, tmp_path):
    p = build_html_report(ana, tmp_path / "r.html")
    assert p.exists()
    html = p.read_text(encoding="utf-8")
    assert "echarts" in html
    assert "核心结论" in html
    assert "目录" in html and 'href="#risks"' in html
    assert 'class="layout"' in html and 'class="content"' in html
    assert "position:sticky" in html
    assert 'id="conclusions"' in html and 'id="risks"' in html
    assert "风险与机会" in html
    assert "行动建议" in html
    assert "附录：口径说明" in html
    assert "医疗数据集" in html
    assert "数据资源" in html  # KPI 卡片包含数据资源
    assert "c_industry" in html
    assert p.stat().st_size > 100000  # 内联 echarts


def test_excel_report(ana, tmp_path):
    from openpyxl import load_workbook
    p = build_excel_report(ana, tmp_path / "r.xlsx")
    assert p.exists()
    wb = load_workbook(p)
    for name in ["运营概览", "行业分布", "定价模式分布", "上架趋势", "数据空间",
                 "运营信号", "风险与机会", "行动建议", "运营洞察"]:
        assert name in wb.sheetnames
    assert wb["上架趋势"]._charts  # 含原生图表
    labels = [r[0].value for r in wb["运营概览"].iter_rows()]
    assert "数据资源总数" in labels

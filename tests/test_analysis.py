import json

import pytest
from idatafield_mcp import analysis, catalog


@pytest.fixture
def patched(monkeypatch, sample_products, sample_spaces, sample_scenes):
    monkeypatch.setattr(catalog, "fetch_all_products", lambda c: sample_products)
    monkeypatch.setattr(catalog, "fetch_all_spaces", lambda c: sample_spaces)
    monkeypatch.setattr(catalog, "fetch_all_scenes", lambda c: sample_scenes)
    monkeypatch.setattr(catalog, "global_search", lambda c, **k: {
        "resourceCount": "5", "totalCount": "10"})
    monkeypatch.setattr(catalog, "list_demands", lambda c, **k: {
        "records": [{"name": "需求A", "industry": "制造业", "region": "安徽",
                     "publishTime": "2026-05-01"}]})
    return None


def test_analysis_overview(patched):
    a = analysis.build_operations_analysis(client=None, top_n=5)
    ov = a["overview"]
    assert ov["productTotal"] == 3
    assert ov["spaceTotal"] == 2
    assert ov["sceneTotal"] == 2
    assert ov["demandTotal"] == 1
    assert ov["resourceTotal"] == 5  # 资源接口不可用时回退全局搜索 resourceCount
    assert ov["globalTotal"] == 10
    assert ov["totalVisits"] == 360
    assert ov["providerCount"] == 2


def test_analysis_resource_total_prefers_resource_list(monkeypatch, patched):
    monkeypatch.setattr(catalog, "list_resources",
                        lambda c, **k: {"total": 6, "records": []})
    a = analysis.build_operations_analysis(client=None)
    assert a["overview"]["resourceTotal"] == 6


def test_analysis_pricing_dist(patched):
    a = analysis.build_operations_analysis(client=None)
    pm = {x["name"]: x["value"] for x in a["products"]["byPricing"]}
    assert pm == {"付费": 1, "免费": 1, "面议": 1}


def test_analysis_trend_and_insights(patched):
    a = analysis.build_operations_analysis(client=None)
    months = {t["month"]: t["count"] for t in a["products"]["publishTrend"]}
    assert months == {"2026-04": 2, "2026-10": 1}
    assert len(a["insights"]) >= 5
    assert a["products"]["topByVisits"][0]["name"] == "医疗数据集"


def test_analysis_spaces(patched):
    a = analysis.build_operations_analysis(client=None)
    assert a["spaces"]["totalProducts"] == 38
    assert a["spaces"]["totalMembers"] == 13
    assert a["spaces"]["topByProducts"][0]["name"] == "卫生空间"


def test_analysis_signals(patched):
    a = analysis.build_operations_analysis(client=None)
    sig = a["signals"]
    assert sig["conversion"]["visits"] == 360
    assert sig["conversion"]["uses"] == 6
    assert sig["conversion"]["rate"] == pytest.approx(0.0167, abs=1e-4)
    assert sig["publishing"]["peakMonth"] == "2026-04"
    assert sig["publishing"]["peakShare"] == pytest.approx(0.6667, abs=1e-4)
    assert sig["demand"]["productsPerDemand"] == 3.0
    assert sig["spaces"]["zeroTradeCount"] == 1
    assert sig["spaces"]["zeroTradeShare"] == 0.5
    assert sig["providers"]["cr3Products"] == 100.0
    assert sig["pricing"]["paidShare"] == pytest.approx(0.3333, abs=1e-4)
    assert sig["hotProducts"]["healthCount"] == 1
    for group in sig.values():
        assert isinstance(group, dict) and group


def test_analysis_signals_filtered_by_sections(patched):
    a = analysis.build_operations_analysis(client=None, sections="pricing")
    assert set(a["signals"]) <= {"conversion", "pricing"}


def test_analysis_risks_and_actions(patched):
    a = analysis.build_operations_analysis(client=None)
    titles = [r["title"] for r in a["risks"]]
    assert "流量转化偏低" in titles
    assert "需求侧活跃度低" in titles
    assert "头部集中度偏高" in titles
    assert a["actions"][0]["priority"] == "P0"
    assert 3 <= len(a["actions"]) <= 5
    for x in a["risks"]:
        assert x["kind"] in ("risk", "opportunity")
        assert x["section"] in analysis.SECTION_KEYS


def test_analysis_risks_filtered_by_sections(patched):
    a = analysis.build_operations_analysis(client=None, sections="pricing")
    assert all(r["section"] in ("overview", "pricing") for r in a["risks"])
    assert all(x["section"] in ("overview", "pricing") for x in a["actions"])


def test_apply_narrative_overrides_defaults(patched):
    a = analysis.build_operations_analysis(client=None)
    assert analysis.apply_narrative(a, "") is a
    narrative = json.dumps({
        "risks": [{"kind": "risk", "level": "高", "title": "自定义风险",
                   "detail": "覆盖文案 123"}],
        "actions": [{"priority": "P0", "title": "自定义行动", "detail": "执行动作"}],
    }, ensure_ascii=False)
    out = analysis.apply_narrative(a, narrative)
    assert out["risks"][0]["title"] == "自定义风险"
    assert out["risks"][0]["level"] == "高"
    assert out["actions"][0]["title"] == "自定义行动"
    assert len(out["actions"]) == 1


def test_apply_narrative_rejects_invalid(patched):
    a = analysis.build_operations_analysis(client=None)
    with pytest.raises(ValueError):
        analysis.apply_narrative(a, "{bad json")
    with pytest.raises(ValueError):
        analysis.apply_narrative(a, json.dumps({
            "actions": [{"priority": "P9", "title": "x", "detail": "y"}]}))


def test_analysis_provider_concentration(patched):
    a = analysis.build_operations_analysis(client=None)
    c = a["products"]["concentration"]
    assert c["cr3Products"] == 100.0
    assert c["providerCount"] == 2
    assert len(a["products"]["providerStats"]) == 2
    assert a["products"]["providerStats"][0]["name"] == "甲医院"


def test_sections_keep_relevant_actions(patched):
    a = analysis.build_operations_analysis(client=None, sections="providers")
    assert any(x["section"] == "providers" for x in a["actions"])

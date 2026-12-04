"""星罗数场运营情况分析引擎（pandas 聚合 + 自动洞察）。"""
from __future__ import annotations

import collections
from datetime import datetime

import pandas as pd

from . import catalog
from .client import ApiClient
from .constants import classify_pricing, product_type_label, space_type_label, subject_label


SECTION_KEYS = ["overview", "supply", "providers", "pricing", "trend",
                "spaces", "scenes", "demands"]
SECTION_LABELS = {
    "overview": "运营概览与核心洞察",
    "supply": "产品供给结构（行业/主体/类型）",
    "providers": "供方竞争与热门产品",
    "pricing": "定价模式",
    "trend": "上架趋势",
    "spaces": "数据空间生态",
    "scenes": "应用场景",
    "demands": "数据需求",
}


def normalize_sections(sections=None) -> list:
    """规范化维度选择；overview 始终保留。"""
    if not sections:
        return list(SECTION_KEYS)
    if isinstance(sections, str):
        sections = [x.strip() for x in sections.replace("，", ",").split(",") if x.strip()]
    picked = [x for x in sections if x in SECTION_KEYS]
    if "overview" not in picked:
        picked = ["overview"] + picked
    return picked or list(SECTION_KEYS)


def _counter_to_list(counter: collections.Counter, top=None):
    items = counter.most_common(top)
    return [{"name": k, "value": v} for k, v in items]


def build_operations_analysis(client: ApiClient, *, top_n=10, sections=None) -> dict:
    products_raw = catalog.fetch_all_products(client)
    spaces_raw = catalog.fetch_all_spaces(client)
    scenes_raw = catalog.fetch_all_scenes(client)
    try:
        overview = catalog.global_search(client, page_size=1)
    except Exception:
        overview = {}
    try:
        demands = catalog.list_demands(client, page_size=100).get("records", [])
    except Exception:
        demands = []

    rows = []
    for p in products_raw:
        rows.append({
            "name": p.get("productName"),
            "industry": p.get("industryName") or p.get("industryClassify") or "未分类",
            "provider": p.get("providerName") or "未知",
            "subject": subject_label(p.get("dataSubject")),
            "type": product_type_label(p.get("productType")),
            "pricing": classify_pricing(p),
            "visits": int(p.get("visitCount") or 0),
            "uses": int(p.get("useCount") or 0),
            "publish": (p.get("publishTime") or "")[:10],
            "month": (p.get("publishTime") or "")[:7],
            "space": p.get("dataSpaceStr") or (p.get("dataSpaces") or [""])[0],
            "region": p.get("productRegionName") or "未标注",
        })
    df = pd.DataFrame(rows)

    def dist(col, top=None):
        if df.empty:
            return []
        return _counter_to_list(collections.Counter(df[col]), top)

    # 上架趋势（按月）
    trend = []
    if not df.empty:
        mc = collections.Counter(m for m in df["month"] if m)
        trend = [{"month": k, "count": v} for k, v in sorted(mc.items())]

    # 热门产品 / 供方
    top_products = []
    top_providers_visit = []
    if not df.empty:
        tp = df.sort_values("visits", ascending=False).head(top_n)
        top_products = [{"name": r["name"], "provider": r["provider"],
                         "industry": r["industry"], "visits": int(r["visits"]),
                         "pricing": r["pricing"]} for _, r in tp.iterrows()]
        pv = df.groupby("provider")["visits"].sum().sort_values(ascending=False).head(top_n)
        top_providers_visit = [{"name": k, "visits": int(v)} for k, v in pv.items()]

    total_visits = int(df["visits"].sum()) if not df.empty else 0
    total_uses = int(df["uses"].sum()) if not df.empty else 0

    # 空间分析
    space_rows = []
    for s in spaces_raw:
        space_rows.append({
            "name": s.get("spaceName"),
            "type": space_type_label(s.get("spaceType")),
            "owner": s.get("identityName") or s.get("ownerName"),
            "products": int(s.get("productCount") or 0),
            "members": int(s.get("memberCount") or 0),
            "trades": int(s.get("tradePriceCount") or 0),
        })
    sdf = pd.DataFrame(space_rows)
    space_by_type = _counter_to_list(collections.Counter(sdf["type"])) if not sdf.empty else []
    top_spaces = []
    if not sdf.empty:
        ts = sdf.sort_values("products", ascending=False).head(top_n)
        top_spaces = ts.to_dict("records")

    # 场景分析
    scene_by_industry = _counter_to_list(
        collections.Counter(s.get("industryName") or "未分类" for s in scenes_raw), top_n)
    top_scenes = sorted(
        [{"name": s.get("name"), "industry": s.get("industryName"),
          "space": s.get("spaceName"), "visits": int(s.get("visitCount") or 0)}
         for s in scenes_raw], key=lambda x: x["visits"], reverse=True)[:top_n]

    pricing_dist = dist("pricing")
    subject_dist = dist("subject")
    industry_dist = dist("industry", top_n)
    provider_dist = dist("provider", top_n)
    type_dist = dist("type")

    # 供方竞争：明细 + 集中度
    provider_stats = []
    if not df.empty:
        for pname, g in df.groupby("provider"):
            mode_ind = g["industry"].mode()
            provider_stats.append({
                "name": pname,
                "products": int(len(g)),
                "visits": int(g["visits"].sum()),
                "avgVisits": round(float(g["visits"].mean()), 1),
                "topIndustry": str(mode_ind.iat[0]) if not mode_ind.empty else "",
                "pricing": {k: int(v) for k, v in collections.Counter(g["pricing"]).items()},
            })
        provider_stats.sort(key=lambda x: (-x["products"], -x["visits"]))
        by_prod = sorted([x["products"] for x in provider_stats], reverse=True)
        by_vis = sorted([x["visits"] for x in provider_stats], reverse=True)
        tp_total = len(df)
        tv_total = total_visits or 1
        concentration = {
            "cr3Products": round(sum(by_prod[:3]) / tp_total * 100, 1),
            "cr5Products": round(sum(by_prod[:5]) / tp_total * 100, 1),
            "cr3Visits": round(sum(by_vis[:3]) / tv_total * 100, 1),
            "cr5Visits": round(sum(by_vis[:5]) / tv_total * 100, 1),
            "hhiProducts": round(sum((x / tp_total * 100) ** 2 for x in by_prod)),
            "providerCount": len(provider_stats),
        }
    else:
        concentration = {}

    analysis = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overview": {
            "productTotal": len(products_raw),
            "spaceTotal": len(spaces_raw),
            "sceneTotal": len(scenes_raw),
            "demandTotal": len(demands),
            "resourceTotal": overview.get("resourceCount"),
            "globalTotal": overview.get("totalCount"),
            "totalVisits": total_visits,
            "totalUses": total_uses,
            "providerCount": int(df["provider"].nunique()) if not df.empty else 0,
            "industryCount": int(df["industry"].nunique()) if not df.empty else 0,
        },
        "products": {
            "byIndustry": industry_dist,
            "byProvider": provider_dist,
            "bySubject": subject_dist,
            "byType": type_dist,
            "byPricing": pricing_dist,
            "byRegion": dist("region", top_n),
            "publishTrend": trend,
            "topByVisits": top_products,
            "topProvidersByVisits": top_providers_visit,
            "providerStats": provider_stats[:top_n],
            "concentration": concentration,
            "avgVisits": round(total_visits / len(products_raw), 1) if products_raw else 0,
        },
        "spaces": {
            "byType": space_by_type,
            "topByProducts": top_spaces,
            "totalProducts": int(sdf["products"].sum()) if not sdf.empty else 0,
            "totalMembers": int(sdf["members"].sum()) if not sdf.empty else 0,
        },
        "scenes": {
            "byIndustry": scene_by_industry,
            "topByVisits": top_scenes,
        },
        "demands": demands,
    }
    analysis["insights"] = _build_insights(analysis)
    analysis["sections"] = normalize_sections(sections)
    return _prune_sections(analysis)


def _prune_sections(a: dict) -> dict:
    """按选定维度裁剪分析结果；overview 始终保留。"""
    secs = a["sections"]
    out = {"generatedAt": a["generatedAt"], "sections": secs, "insights": a["insights"]}
    if "overview" in secs:
        out["overview"] = a["overview"]
    p = {}
    prod = a["products"]
    if "supply" in secs:
        for k in ("byIndustry", "bySubject", "byType"):
            p[k] = prod[k]
    if "providers" in secs:
        for k in ("byProvider", "topProvidersByVisits", "topByVisits",
                  "providerStats", "concentration"):
            p[k] = prod[k]
    if "pricing" in secs:
        p["byPricing"] = prod["byPricing"]
    if "trend" in secs:
        p["publishTrend"] = prod["publishTrend"]
    if "overview" in secs:
        p["avgVisits"] = prod["avgVisits"]
    if p:
        out["products"] = p
    if "spaces" in secs:
        out["spaces"] = a["spaces"]
    if "scenes" in secs:
        out["scenes"] = a["scenes"]
    if "demands" in secs:
        out["demands"] = a["demands"]
    return out


def _build_insights(a: dict) -> list:
    ins = []
    ov = a["overview"]
    p = a["products"]
    ins.append(
        f"平台当前汇聚数据产品 {ov['productTotal']} 个、数据空间 {ov['spaceTotal']} 个、"
        f"应用场景 {ov['sceneTotal']} 个、数据需求 {ov['demandTotal']} 条，"
        f"覆盖 {ov['industryCount']} 个行业、{ov['providerCount']} 家供方主体。")
    if p["byIndustry"]:
        top = p["byIndustry"][0]
        ins.append(f"行业供给以「{top['name']}」最为集中（{top['value']} 个产品），"
                   f"前三行业合计占比 "
                   f"{round(sum(x['value'] for x in p['byIndustry'][:3]) / max(ov['productTotal'],1) * 100, 1)}%。")
    if p["bySubject"]:
        sm = {x["name"]: x["value"] for x in p["bySubject"]}
        ins.append(f"数据主体构成：公共数据 {sm.get('公共数据',0)} 个、企业数据 {sm.get('企业数据',0)} 个、"
                   f"个人信息 {sm.get('个人信息',0)} 个，公共与企业数据是供给主力。")
    if p["byPricing"]:
        pm = {x["name"]: x["value"] for x in p["byPricing"]}
        ins.append(f"定价模式：付费 {pm.get('付费',0)} 个、免费 {pm.get('免费',0)} 个、面议 {pm.get('面议',0)} 个，"
                   f"商业化产品占比 {round(pm.get('付费',0)/max(ov['productTotal'],1)*100,1)}%。")
    if p["publishTrend"]:
        peak = max(p["publishTrend"], key=lambda x: x["count"])
        ins.append(f"上架高峰出现在 {peak['month']}（{peak['count']} 个），反映平台集中上线/运营推广节点。")
    if p.get("concentration"):
        c = p["concentration"]
        ins.append(f"供方集中度：产品 CR3 {c.get('cr3Products',0)}%、CR5 {c.get('cr5Products',0)}%；"
                   f"访问 CR3 {c.get('cr3Visits',0)}%；HHI {c.get('hhiProducts',0)}（越高越集中）。")
    if p["topByVisits"]:
        hot = p["topByVisits"][0]
        ins.append(f"访问量最高产品为「{hot['name']}」（{hot['visits']} 次），"
                   f"平台产品累计访问 {ov['totalVisits']} 次、平均 {p['avgVisits']} 次/产品。")
    if a["spaces"]["byType"]:
        st = {x["name"]: x["value"] for x in a["spaces"]["byType"]}
        ins.append(f"数据空间以行业型为主（行业 {st.get('行业数据空间',0)} 个、企业 {st.get('企业数据空间',0)} 个），"
                   f"空间累计挂载产品 {a['spaces']['totalProducts']} 个、成员 {a['spaces']['totalMembers']} 个。")
    if ov["demandTotal"] and ov["productTotal"]:
        ins.append(f"供需比：{ov['demandTotal']} 条需求对应 {ov['productTotal']} 个产品，"
                   f"需求侧活跃度相对较低，可加强需求发布与供需撮合运营。")
    return ins

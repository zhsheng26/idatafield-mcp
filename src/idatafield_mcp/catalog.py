"""公开门户数据访问与字段归一化。"""
from __future__ import annotations

from .client import ApiClient
from .constants import (
    PRODUCT_QUERY_DEFAULT, RESOURCE_QUERY_DEFAULT, classify_pricing,
    product_type_label, space_type_label, subject_label,
)

PRODUCT_PAGE = "/serviceNode/product/portal/page"
PRODUCT_DETAIL = "/serviceNode/product/portal/detail/"
SPACE_PAGE = "/serviceNode/data-spaces/dataSpaces/page"
SPACE_CLASS = "/serviceNode/data-spaces/dataSpaces/classification"
DEMAND_PAGE = "/serviceNode/demand/demandCenter/page"
DEMAND_DETAIL = "/serviceNode/demand/demandCenter/details/"
SCENE_PAGE = "/serviceNode/application/scene/data-space/page"
RESOURCE_PAGE = "/serviceNode/resource/list"
GLOBAL_SEARCH = "/serviceNode/home/data-spaces/global"
NEWS_PAGE = "/pad/industryNewss/home-page/list"
NEWS_CAROUSEL = "/pad/industryNewss/top-carousel/list"


def normalize_product(p: dict) -> dict:
    return {
        "productId": p.get("productId"),
        "productName": p.get("productName"),
        "productType": product_type_label(p.get("productType")),
        "industry": p.get("industryName") or p.get("industryClassify") or "未分类",
        "provider": p.get("providerName"),
        "dataSubject": subject_label(p.get("dataSubject")),
        "pricing": classify_pricing(p),
        "price": p.get("price"),
        "visitCount": p.get("visitCount") or 0,
        "useCount": p.get("useCount") or 0,
        "publishTime": p.get("publishTime"),
        "dataSpaces": p.get("dataSpaces") or [],
        "dataSpaceStr": p.get("dataSpaceStr"),
        "region": p.get("productRegionName") or "",
        "description": (p.get("description") or "")[:300],
    }


def search_products(client: ApiClient, *, keyword="", product_type="", industry="",
                    is_free="", data_subject="", provider="", region="",
                    start_time="", end_time="", sort_by="", order="DESC",
                    page=1, page_size=20) -> dict:
    body = dict(PRODUCT_QUERY_DEFAULT)
    body.update({
        "keyword": keyword, "productName": keyword, "productType": product_type,
        "industry": industry, "isFree": is_free, "dataSubject": data_subject,
        "providerName": provider, "productRegionProvince": region,
        "startTime": start_time, "endTime": end_time,
        "pageNum": page, "pageSize": page_size,
    })
    if sort_by == "visit":
        body["accessCountOrder"] = order
    elif sort_by == "publish":
        body["publishTimeOrder"] = order
    data = client.post(PRODUCT_PAGE, body) or {}
    recs = [normalize_product(p) for p in (data.get("records") or [])]
    return {"total": data.get("total", 0), "page": page, "pageSize": page_size,
            "records": recs}


def get_product_detail(client: ApiClient, product_id: str) -> dict:
    data = client.get(PRODUCT_DETAIL + product_id,
                      cache_key=f"pdetail:{product_id}") or {}
    base = normalize_product(data)
    base["measures"] = data.get("measures")
    base["usageScope"] = data.get("usageScope")
    base["dataSpaceIdNames"] = data.get("dataSpaceIdNames")
    base["fullDescription"] = data.get("description")
    return base


def fetch_all_products(client: ApiClient) -> list:
    cached = client.cache.get("all_products")
    if cached is not None:
        return cached
    raw = client.fetch_all(PRODUCT_PAGE, PRODUCT_QUERY_DEFAULT)
    client.cache.set("all_products", raw)
    return raw


def list_spaces(client: ApiClient, *, keyword="", space_type="", page=1,
                page_size=20) -> dict:
    body = {"spaceName": keyword, "pageNum": page, "pageSize": page_size}
    if space_type:
        body["spaceType"] = space_type
    data = client.post(SPACE_PAGE, body) or {}
    recs = []
    for s in data.get("records") or []:
        recs.append({
            "spaceId": s.get("spaceId"), "spaceName": s.get("spaceName"),
            "spaceType": space_type_label(s.get("spaceType")),
            "description": (s.get("spaceDescription") or "")[:200],
            "ownerName": s.get("identityName") or s.get("ownerName"),
            "memberCount": s.get("memberCount"), "productCount": s.get("productCount"),
            "tradePriceCount": s.get("tradePriceCount"),
            "auditTime": s.get("auditTime"),
        })
    cls = client.get(SPACE_CLASS, cache_key="space_class") or {}
    return {"total": data.get("total", 0), "records": recs,
            "classification": cls.get("classifications", []),
            "spaceTotal": cls.get("total")}


def fetch_all_spaces(client: ApiClient) -> list:
    cached = client.cache.get("all_spaces")
    if cached is not None:
        return cached
    raw = client.fetch_all(SPACE_PAGE, {"spaceName": ""})
    client.cache.set("all_spaces", raw)
    return raw


def list_demands(client: ApiClient, *, keyword="", page=1, page_size=20) -> dict:
    body = {"pageNum": page, "pageSize": page_size}
    if keyword:
        body["name"] = keyword
    data = client.post(DEMAND_PAGE, body) or {}
    recs = []
    for d in data.get("records") or []:
        recs.append({
            "id": d.get("id"), "code": d.get("code"), "name": d.get("name"),
            "industry": d.get("industryName"), "region": d.get("regionName"),
            "summary": d.get("summary"), "applyScene": d.get("applyScene"),
            "budgetType": d.get("budgetType"), "budgetAmount": d.get("budgetAmount"),
            "publishTime": d.get("publishTime"), "status": d.get("status"),
        })
    return {"total": data.get("total", 0), "records": recs}


def get_demand_detail(client: ApiClient, demand_id: str) -> dict:
    return client.get(DEMAND_DETAIL + demand_id, cache_key=f"ddetail:{demand_id}") or {}


def list_scenes(client: ApiClient, *, space_id="", page=1, page_size=20) -> dict:
    body = {"pageNum": page, "pageSize": page_size}
    if space_id:
        body["spaceId"] = space_id
    data = client.post(SCENE_PAGE, body) or {}
    recs = []
    for s in data.get("records") or []:
        recs.append({
            "id": s.get("id"), "name": s.get("name"),
            "industry": s.get("industryName"), "spaceName": s.get("spaceName"),
            "identityName": s.get("identityName"),
            "introduction": (s.get("introduction") or "")[:200],
            "releaseTime": s.get("releaseTime"), "visitCount": s.get("visitCount"),
        })
    return {"total": data.get("total", 0), "records": recs}


def fetch_all_scenes(client: ApiClient) -> list:
    cached = client.cache.get("all_scenes")
    if cached is not None:
        return cached
    raw = client.fetch_all(SCENE_PAGE, {})
    client.cache.set("all_scenes", raw)
    return raw


def normalize_resource(r: dict) -> dict:
    return {
        "resourceId": r.get("resourceId"),
        "resourceName": r.get("resourceName"),
        "industry": r.get("industryName") or r.get("industry") or "未分类",
        "owner": r.get("resourceOwner") or r.get("providerName"),
        "format": r.get("resourceFormat"),
        "dataSource": r.get("dataSource"),
        "region": r.get("regionNodeName") or "",
        "status": r.get("resourceStatus"),
        "abstract": (r.get("resourceAbstract") or "")[:300],
        "firstTime": r.get("firstTime"),
        "latestTime": r.get("latestTime"),
    }


def list_resources(client: ApiClient, *, keyword="", page=1, page_size=20) -> dict:
    body = dict(RESOURCE_QUERY_DEFAULT)
    body.update({"resourceName": keyword, "keyword": keyword,
                 "pageNum": page, "pageSize": page_size})
    data = client.post(RESOURCE_PAGE, body) or {}
    records = data.get("records") or data.get("list") or []
    return {"total": data.get("total", 0),
            "records": [normalize_resource(r) for r in records]}


def global_search(client: ApiClient, *, keyword="", page=1, page_size=20) -> dict:
    body = {"pageNum": page, "pageSize": page_size, "keyword": keyword}
    data = client.post(GLOBAL_SEARCH, body) or {}
    return {
        "totalCount": data.get("totalCount"), "productCount": data.get("productCount"),
        "spaceCount": data.get("spaceCount"), "resourceCount": data.get("resourceCount"),
        "demandCount": data.get("demandCount"), "sceneCount": data.get("sceneCount"),
        "records": data.get("spaceGlobalList") or [],
    }


def list_news(client: ApiClient, *, keyword="", page=1, page_size=20) -> dict:
    body = {"pageNum": page, "pageSize": page_size, "keyWord": keyword}
    data = client.post(NEWS_PAGE, body) or {}
    return {"total": data.get("total", 0), "records": data.get("list") or []}

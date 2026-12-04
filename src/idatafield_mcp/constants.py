"""平台枚举与字段映射（依据前端源码与实测接口）。"""

BASE_URL = "https://www.idatafield.com/prod-api"
SSO_LOGIN_PATH = "/serviceNode/idp/login"
AUTH_INFO_PATH = "/auth/auth-info/detail"
GET_TOKEN_PATH = "/auth/getToken"
DEFAULT_REDIRECT = "https://www.idatafield.com/homePage/index"

# 客户端头兜底常量（正常从 /auth/auth-info/detail 动态获取）
FALLBACK_CLIENT_ID = "starfish"
FALLBACK_REALM = "202412191656034690WOe4TECh1sNzcN"

DATA_SUBJECT = {"01": "个人信息", "02": "企业数据", "03": "公共数据"}
PRODUCT_TYPE = {"01": "数据集", "02": "数据服务/模型"}
SPACE_TYPE = {1: "企业数据空间", 2: "行业数据空间", 3: "城市数据空间",
              4: "个人数据空间", 5: "跨境数据空间"}
UPDATE_FREQ_UNIT = {"1": "每天", "2": "每周", "3": "每月", "4": "每季度",
                    "5": "每年", "6": "不更新"}

# 产品列表查询的完整默认请求体（portal/page 要求字段齐全）
PRODUCT_QUERY_DEFAULT = {
    "isFree": "", "industryLarge": "", "industryMiddle": "", "keyword": "",
    "productName": "", "industry": "", "industryCategory": [], "productType": "",
    "deliveryMethod": "", "startTime": "", "endTime": "", "dataSubject": "",
    "pageNum": 1, "pageSize": 20, "accessCountOrder": "", "publishTimeOrder": "",
    "productId": "", "providerName": "", "productRegionProvince": "",
    "updateFrequencyUnit": "",
}

RESOURCE_QUERY_DEFAULT = {
    "pageNum": 1, "pageSize": 20, "industry": "", "resourceFormat": "",
    "viewSort": None, "dataSizeSort": None, "dateSort": 0, "resourceName": "",
    "spaceId": "", "provider": "", "dataSource": "", "registerStatus": 1,
    "homePage": 1, "keyword": "", "searchField": "",
}

ORDER_QUERY_DEFAULT = {
    "flag": 0, "type": 1, "productOrderId": "", "providerName": "", "productId": "",
    "productName": "", "deliveryStatus": "", "startTime": "", "endTime": "",
    "dateRange": [], "pageNumber": 1, "pageSize": 20,
}

TRANSACTION_QUERY_DEFAULT = {
    "recordType": 2, "provider": "", "type": 1, "orderStatus": None, "name": "",
    "pageNum": 1, "pageSize": 20,
}


def classify_pricing(product: dict) -> str:
    """按平台口径分类：免费 / 付费 / 面议（已验证复现 isFree 筛选 6/327/39）。

    规则：price 字段为数值时 >0 付费、=0 免费；price 为空时看 measures 及
    periodMethods 价格，有正价则付费，否则全为 type7(协商) 则面议，其余免费。
    """
    measures = product.get("measures") or []
    prices = []
    for m in measures:
        try:
            prices.append(float(m.get("price") or 0))
        except (TypeError, ValueError):
            pass
        for pm in (m.get("periodMethods") or []):
            try:
                prices.append(float(pm.get("price") or 0))
            except (TypeError, ValueError):
                pass
    top = product.get("price")
    if top is not None:
        try:
            return "付费" if float(top) > 0 else "免费"
        except (TypeError, ValueError):
            pass
    if any(x > 0 for x in prices):
        return "付费"
    types = {m.get("type") for m in measures}
    if types and types <= {"7"}:
        return "面议"
    if measures:
        return "免费"
    return "面议"


def subject_label(code) -> str:
    return DATA_SUBJECT.get(str(code), "其他")


def product_type_label(code) -> str:
    return PRODUCT_TYPE.get(str(code), str(code) or "未知")


def space_type_label(code) -> str:
    try:
        return SPACE_TYPE.get(int(code), "其他")
    except (TypeError, ValueError):
        return "其他"

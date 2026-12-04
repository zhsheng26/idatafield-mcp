"""登录态个人/账户数据访问。需配置 IDATAFIELD_USERNAME/PASSWORD。"""
from __future__ import annotations

from .client import ApiClient, ApiError
from .constants import ORDER_QUERY_DEFAULT, TRANSACTION_QUERY_DEFAULT

PROFILE = "/pad/person-center/user"
ORDER_LIST = "/serviceNode/data-product-order/list"
TX_SUMMARY = "/serviceNode/data-product-order/transaction/record/summary"
TX_LIST = "/serviceNode/data-product-order/transaction/record/list"
USE_DETAIL = "/serviceNode/data-product-order/use-detail-list"
USE_STATIC = "/serviceNode/data-product-order/use-detail-static/"
ORDER_HEAD = "/serviceNode/account/orderHead/info"
PAYMENT_INFO = "/serviceNode/account/payment/info"
JOINED_SPACES = "/serviceNode/data-spaces/joined/list"
MANAGED_SPACES = "/serviceNode/data-spaces/managed/list"
MESSAGE_CENTER = "/pad/message/center/list"
DEMAND_RESPONSE = "/serviceNode/demand/response/person/page"


def _require_auth(client: ApiClient):
    if not client.auth.is_configured:
        raise ApiError(
            "此工具需要登录态。请设置环境变量 IDATAFIELD_TOKEN，或同时设置 "
            "IDATAFIELD_USERNAME 与 IDATAFIELD_PASSWORD 后重启 MCP 服务器。")

def get_profile(client: ApiClient) -> dict:
    _require_auth(client)
    return client.get(PROFILE, authed=True) or {}


def list_orders(client: ApiClient, *, flag=0, product_name="", provider="",
                start_time="", end_time="", page=1, page_size=20) -> dict:
    _require_auth(client)
    body = dict(ORDER_QUERY_DEFAULT)
    body.update({"flag": flag, "productName": product_name, "providerName": provider,
                 "startTime": start_time, "endTime": end_time,
                 "pageNumber": page, "pageSize": page_size})
    data = client.post(ORDER_LIST, body, authed=True) or {}
    return {"total": data.get("total", 0),
            "records": data.get("records") or data.get("list") or []}


def transaction_summary(client: ApiClient, *, record_type=2, type_=1) -> dict:
    _require_auth(client)
    body = dict(TRANSACTION_QUERY_DEFAULT)
    body.update({"recordType": record_type, "type": type_})
    return client.post(TX_SUMMARY, body, authed=True) or {}


def transaction_records(client: ApiClient, *, record_type=2, type_=1,
                        page=1, page_size=20) -> dict:
    _require_auth(client)
    body = dict(TRANSACTION_QUERY_DEFAULT)
    body.update({"recordType": record_type, "type": type_,
                 "pageNum": page, "pageSize": page_size})
    data = client.post(TX_LIST, body, authed=True) or {}
    return {"total": data.get("total", 0), "records": data.get("list") or []}


def usage_details(client: ApiClient, *, product_name="", page=1, page_size=20) -> dict:
    _require_auth(client)
    body = {"providerName": "", "productOrderId": "", "productName": product_name,
            "pageNumber": page, "pageSize": page_size}
    data = client.post(USE_DETAIL, body, authed=True) or {}
    return {"total": data.get("total", 0), "records": data.get("list") or []}


def account_summary(client: ApiClient) -> dict:
    _require_auth(client)
    head = client.get(ORDER_HEAD, authed=True) or {}
    pay = client.get(PAYMENT_INFO, authed=True) or {}
    return {"invoiceHead": head, "paymentAccount": pay}


def my_spaces(client: ApiClient, *, managed=False, page=1, page_size=20) -> dict:
    _require_auth(client)
    path = MANAGED_SPACES if managed else JOINED_SPACES
    data = client.post(path, {"pageNum": page, "pageSize": page_size}, authed=True) or {}
    return {"total": data.get("total", 0),
            "records": data.get("list") or data.get("records") or []}


def my_messages(client: ApiClient) -> dict:
    _require_auth(client)
    return client.get(MESSAGE_CENTER, authed=True) or {}


def my_demand_responses(client: ApiClient, *, page=1, page_size=20) -> dict:
    _require_auth(client)
    data = client.post(DEMAND_RESPONSE, {"pageNum": page, "pageSize": page_size},
                       authed=True) or {}
    return {"total": data.get("total", 0), "records": data.get("list") or []}



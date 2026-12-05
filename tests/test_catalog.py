import httpx
import respx

from idatafield_mcp import catalog
from idatafield_mcp.auth import AuthManager
from idatafield_mcp.client import ApiClient
from idatafield_mcp.constants import BASE_URL


def _client():
    auth = AuthManager(username="", password="")
    auth._client_headers = {"client_id": "starfish", "X-Client-Id": "starfish",
                            "realm": "r", "User-Agent": "test"}
    return ApiClient(auth)


@respx.mock
def test_list_resources_uses_portal_endpoint():
    route = respx.post(BASE_URL + "/serviceNode/resource/list").mock(return_value=httpx.Response(
        200, json={"code": 200, "data": {"total": 2, "records": [
            {"resourceId": "R1", "resourceName": "医疗资源", "industry": "Q",
             "resourceOwner": "某医院", "resourceFormat": "数据库", "dataSource": "02",
             "resourceStatus": "02", "regionNodeName": "安徽",
             "firstTime": "2026-01-01 10:00:00", "latestTime": "2026-02-01 10:00:00",
             "resourceAbstract": "区域医疗健康数据资源"}]}}))
    out = catalog.list_resources(_client(), keyword="医疗")
    assert route.call_count == 1
    assert out["total"] == 2
    rec = out["records"][0]
    assert rec["resourceName"] == "医疗资源"
    assert rec["owner"] == "某医院"
    assert rec["industry"] == "Q"
    assert rec["region"] == "安徽"
    assert rec["abstract"] == "区域医疗健康数据资源"

import httpx
import pytest
import respx
from idatafield_mcp.auth import AuthManager
from idatafield_mcp.client import ApiClient, ApiError
from idatafield_mcp.constants import BASE_URL, AUTH_INFO_PATH


@pytest.fixture
def client():
    auth = AuthManager(username="", password="")
    auth._client_headers = {"client_id": "starfish", "X-Client-Id": "starfish",
                            "realm": "r", "User-Agent": "test"}
    return ApiClient(auth)


@respx.mock
def test_post_success(client):
    respx.post(BASE_URL + "/x").mock(return_value=httpx.Response(
        200, json={"code": 200, "msg": "ok", "data": {"total": 1, "records": [{"a": 1}]}}))
    data = client.post("/x", {"pageNum": 1})
    assert data["total"] == 1


@respx.mock
def test_error_mapping(client):
    respx.post(BASE_URL + "/x").mock(return_value=httpx.Response(
        200, json={"code": -1, "msg": "当前用户未注册主体信息"}))
    with pytest.raises(ApiError) as e:
        client.post("/x", {})
    assert "未注册主体" in str(e.value)


@respx.mock
def test_500_retry_then_fail(client):
    route = respx.post(BASE_URL + "/x").mock(return_value=httpx.Response(
        200, json={"code": 500, "msg": "系统异常"}))
    with pytest.raises(ApiError):
        client.post("/x", {})
    assert route.call_count == 2  # 重试一次


@respx.mock
def test_fetch_all_pagination(client):
    def handler(request):
        import json
        body = json.loads(request.content)
        pn = body["pageNum"]
        recs = [{"id": i} for i in range((pn - 1) * 100, min(pn * 100, 250))]
        return httpx.Response(200, json={"code": 200, "data": {"total": 250, "records": recs}})
    respx.post(BASE_URL + "/list").mock(side_effect=handler)
    out = client.fetch_all("/list", {})
    assert len(out) == 250


@respx.mock
def test_cache(client):
    route = respx.get(BASE_URL + "/c").mock(return_value=httpx.Response(
        200, json={"code": 200, "data": {"v": 1}}))
    a = client.get("/c", cache_key="k")
    b = client.get("/c", cache_key="k")
    assert a == b
    assert route.call_count == 1

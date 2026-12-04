import httpx
import pytest
import respx
from idatafield_mcp.constants import BASE_URL


@respx.mock
def test_configure_credentials_token(tmp_path, monkeypatch):
    monkeypatch.setenv("IDATAFIELD_CACHE_DIR", str(tmp_path))
    from idatafield_mcp import server
    server._auth.clear()
    respx.get(BASE_URL + "/pad/person-center/user").mock(
        return_value=httpx.Response(200, json={"code": 200, "data": {"userName": "u1", "id": "1"}}))
    r = server.configure_credentials(token="opaque-token")
    assert r["ok"] is True
    assert r["mode"] == "authenticated"
    assert server._auth.status()["authSource"] == "token"
    out = server.logout()
    assert out["ok"] is True
    assert server._auth.status()["mode"] == "public"


def test_configure_credentials_requires_input():
    from idatafield_mcp import server
    r = server.configure_credentials()
    assert r["ok"] is False

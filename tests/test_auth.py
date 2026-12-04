import base64
import json
import time
import httpx
import pytest
import respx
from idatafield_mcp.auth import AuthManager, AuthError, _jwt_exp
from idatafield_mcp.constants import BASE_URL, SSO_LOGIN_PATH, GET_TOKEN_PATH


def _fake_jwt(exp):
    payload = base64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=")
    return f"header.{payload}.sig"


def test_jwt_exp():
    assert _jwt_exp(_fake_jwt(1234567890)) == 1234567890
    assert _jwt_exp("bad") == 0.0


def test_no_credentials_raises():
    auth = AuthManager(username="", password="")
    with pytest.raises(AuthError):
        auth.login()


@respx.mock
def test_login_flow(tmp_path, monkeypatch):
    monkeypatch.setenv("IDATAFIELD_CACHE_DIR", str(tmp_path))
    token = _fake_jwt(time.time() + 3600)
    auth_url = "https://sso.example/realms/datafield/protocol/openid-connect/auth?client_id=starfish&redirect_uri="
    login_html = ('<form id="kc-form-login" action="https://sso.example/login-actions/authenticate?session_code=abc&amp;execution=x">'
                  '</form>')
    respx.get(BASE_URL + SSO_LOGIN_PATH).mock(return_value=httpx.Response(
        401, headers={"location": auth_url}, json={"code": 400001}))
    respx.get(url__startswith="https://sso.example/realms/datafield/protocol/openid-connect/auth").mock(
        return_value=httpx.Response(200, text=login_html))
    respx.post(url__startswith="https://sso.example/login-actions/authenticate").mock(
        return_value=httpx.Response(302, headers={
            "location": "https://www.idatafield.com/homePage/index?state=s&code=CODE123"}))
    respx.get(BASE_URL + GET_TOKEN_PATH).mock(return_value=httpx.Response(
        200, headers={"access_token": token, "id_token": "id"}))
    auth = AuthManager(username="user", password="pass")
    auth._client_headers = {"client_id": "starfish", "X-Client-Id": "starfish", "realm": "r"}
    got = auth.login()
    assert got == token
    assert auth.get_token() == token  # 缓存命中


@respx.mock
def test_login_bad_password(tmp_path, monkeypatch):
    monkeypatch.setenv("IDATAFIELD_CACHE_DIR", str(tmp_path))
    auth_url = "https://sso.example/auth?redirect_uri="
    respx.get(BASE_URL + SSO_LOGIN_PATH).mock(return_value=httpx.Response(
        401, headers={"location": auth_url}))
    respx.get(url__startswith="https://sso.example/auth").mock(return_value=httpx.Response(
        200, text='<form id="kc-form-login" action="https://sso.example/act"></form>'))
    respx.post("https://sso.example/act").mock(return_value=httpx.Response(
        200, text='<p class="error_tips">用户名或密码错误</p>'))
    auth = AuthManager(username="user", password="wrong")
    auth._client_headers = {"client_id": "starfish", "X-Client-Id": "starfish", "realm": "r"}
    with pytest.raises(AuthError):
        auth.login()



def test_token_env_mode():
    tok = _fake_jwt(time.time() + 3600)
    auth = AuthManager(username="", password="", token=tok)
    assert auth.is_configured is True
    assert auth.auth_source == "token"
    assert auth.get_token() == tok
    st = auth.status()
    assert st["mode"] == "authenticated"
    assert st["personalDataAvailable"] is True


def test_token_expired_without_password_raises():
    tok = _fake_jwt(time.time() - 10)
    auth = AuthManager(username="", password="", token=tok)
    with pytest.raises(AuthError):
        auth.get_token()


def test_status_public_mode():
    auth = AuthManager(username="", password="", token="")
    st = auth.status()
    assert st["mode"] == "public"
    assert st["authSource"] == "none"
    assert st["personalDataAvailable"] is False
    assert st["publicDataAvailable"] is True


def test_status_password_mode():
    auth = AuthManager(username="u", password="p", token="")
    st = auth.status()
    assert st["mode"] == "authenticated"
    assert st["authSource"] == "password"

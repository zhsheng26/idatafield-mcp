"""Keycloak SSO 账号密码登录与 token 管理。

流程（逆向自前端）：
1. GET /serviceNode/idp/login?isRegister=0 -> 401 + Location(Keycloak auth URL)
2. 补全 redirect_uri 后 GET auth URL -> 登录页 HTML
3. 解析 kc-form-login 表单 action，POST username/password/phoneActivated=2
4. 302 重定向携带 code
5. GET /auth/getToken?code= (indexUrl=redirect) -> 响应头 access_token

凭据来自环境变量 IDATAFIELD_USERNAME / IDATAFIELD_PASSWORD。
token 缓存到本地文件，过期自动用凭据重新登录。
"""
from __future__ import annotations

import base64
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import quote

import httpx

from .constants import (
    AUTH_INFO_PATH, BASE_URL, DEFAULT_REDIRECT, FALLBACK_CLIENT_ID,
    FALLBACK_REALM, GET_TOKEN_PATH, SSO_LOGIN_PATH,
)

_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


class AuthError(RuntimeError):
    """登录或 token 获取失败。"""


def _cache_path() -> Path:
    base = os.environ.get("IDATAFIELD_CACHE_DIR") or str(Path.home() / ".idatafield-mcp")
    d = Path(base)
    d.mkdir(parents=True, exist_ok=True)
    return d / "token.json"


def _jwt_exp(token: str) -> float:
    """不验签，仅解析 JWT 的 exp 用于过期判断。"""
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload))
        return float(data.get("exp", 0))
    except Exception:
        return 0.0


class AuthManager:
    def __init__(self, username: str | None = None, password: str | None = None,
                 base_url: str = BASE_URL):
        self.username = username or os.environ.get("IDATAFIELD_USERNAME", "")
        self.password = password or os.environ.get("IDATAFIELD_PASSWORD", "")
        self.base_url = base_url.rstrip("/")
        self._client_headers: dict | None = None
        self._token: str | None = None
        self._exp: float = 0.0
        self._load_cache()

    # ---- 客户端头 ----
    def client_headers(self) -> dict:
        if self._client_headers:
            return dict(self._client_headers)
        cid, realm = FALLBACK_CLIENT_ID, FALLBACK_REALM
        try:
            r = httpx.get(self.base_url + AUTH_INFO_PATH,
                          headers={"User-Agent": _UA}, timeout=20)
            d = r.json().get("data") or {}
            cid = d.get("clientId") or cid
            realm = d.get("realm") or realm
        except Exception:
            pass
        self._client_headers = {
            "client_id": cid, "X-Client-Id": cid, "realm": realm,
            "User-Agent": _UA,
        }
        return dict(self._client_headers)

    # ---- 缓存 ----
    def _load_cache(self):
        try:
            data = json.loads(_cache_path().read_text(encoding="utf-8"))
            if data.get("username") == self.username and data.get("access_token"):
                self._token = data["access_token"]
                self._exp = _jwt_exp(self._token)
        except Exception:
            pass

    def _save_cache(self):
        try:
            _cache_path().write_text(json.dumps({
                "username": self.username, "access_token": self._token,
                "exp": self._exp,
            }), encoding="utf-8")
        except Exception:
            pass

    # ---- 登录 ----
    def login(self) -> str:
        if not self.username or not self.password:
            raise AuthError(
                "未配置账户凭据。请设置环境变量 IDATAFIELD_USERNAME 和 "
                "IDATAFIELD_PASSWORD（平台登录手机号/用户名与密码）。")
        ch = self.client_headers()
        with httpx.Client(headers={"User-Agent": _UA}, follow_redirects=False,
                          timeout=30) as c:
            r = c.get(self.base_url + SSO_LOGIN_PATH, params={"isRegister": "0"},
                      headers=ch)
            auth_url = r.headers.get("location")
            if not auth_url:
                raise AuthError(f"未获取到 SSO 登录地址（HTTP {r.status_code}）。")
            if "redirect_uri=" in auth_url:
                auth_url = re.sub(r"redirect_uri=[^&]*",
                                  "redirect_uri=" + quote(DEFAULT_REDIRECT, safe=""),
                                  auth_url)
            else:
                auth_url += "&redirect_uri=" + quote(DEFAULT_REDIRECT, safe="")
            r = c.get(auth_url)
            m = re.search(r'<form id="kc-form-login"[^>]+action="([^"]+)"', r.text)
            if not m:
                raise AuthError("登录页未找到账号密码表单，平台登录方式可能已变更。")
            action = m.group(1).replace("&amp;", "&")
            r = c.post(action, data={
                "username": self.username, "password": self.password,
                "phoneActivated": "2", "login": "",
            })
            if r.status_code != 302:
                tip = re.search(r'(error_tips[^>]*>|kc-feedback[^>]*>)[^<]*', r.text)
                hint = tip.group(0) if tip else ""
                raise AuthError(
                    f"登录失败（HTTP {r.status_code}）。请检查账号密码是否正确。{hint}")
            loc = r.headers.get("location", "")
            cm = re.search(r"[?&]code=([^&]+)", loc)
            if not cm:
                raise AuthError("登录重定向未携带授权码 code。")
            code = cm.group(1)
            r = c.get(self.base_url + GET_TOKEN_PATH, params={"code": code},
                      headers={**ch, "indexUrl": DEFAULT_REDIRECT})
            token = r.headers.get("access_token", "")
            if not token:
                raise AuthError("授权码换取 token 失败（响应头 access_token 为空）。")
        self._token = token
        self._exp = _jwt_exp(token)
        self._save_cache()
        return token

    def get_token(self, force: bool = False) -> str:
        now = time.time()
        if not force and self._token and self._exp - 60 > now:
            return self._token
        return self.login()

    @property
    def has_credentials(self) -> bool:
        return bool(self.username and self.password)

    def auth_headers(self) -> dict:
        h = self.client_headers()
        h["Authorization"] = "Bearer " + self.get_token()
        return h


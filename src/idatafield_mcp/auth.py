"""Keycloak SSO 认证与 token 管理，支持三种模式：

1. IDATAFIELD_TOKEN 直连：直接注入已获取的 access token（无需账号密码）。
2. IDATAFIELD_USERNAME + IDATAFIELD_PASSWORD：账号密码自动登录（token 缓存、过期重登）。
3. 两者都未配置：仅公开数据模式（个人数据工具返回清晰的配置指引，不报错崩溃）。

优先级：显式 token > 本地缓存 token > 账号密码登录。
登录流程（逆向自前端）：
  GET /serviceNode/idp/login -> 401+Location(Keycloak) -> 登录表单 POST
  -> 302 带 code -> GET /auth/getToken 响应头取 access_token
"""
from __future__ import annotations

import base64
import json
import os
import re
import time
from datetime import datetime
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
    """不验签，仅解析 JWT 的 exp 用于过期判断。非 JWT 返回 0（视为未知）。"""
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload))
        return float(data.get("exp", 0))
    except Exception:
        return 0.0


class AuthManager:
    def __init__(self, username: str | None = None, password: str | None = None,
                 token: str | None = None, base_url: str = BASE_URL):
        self.username = username if username is not None else os.environ.get("IDATAFIELD_USERNAME", "")
        self.password = password if password is not None else os.environ.get("IDATAFIELD_PASSWORD", "")
        self.token_env = (token if token is not None
                          else os.environ.get("IDATAFIELD_TOKEN", "")).strip()
        self.base_url = base_url.rstrip("/")
        self._client_headers: dict | None = None
        self._token: str | None = None
        self._exp: float = _jwt_exp(self.token_env) if self.token_env else 0.0
        self._loaded_from_cache = False
        self._load_cache()

    # ---- 能力状态 ----
    @property
    def has_password_credentials(self) -> bool:
        return bool(self.username and self.password)

    @property
    def has_token(self) -> bool:
        return bool(self.token_env or self._token)

    @property
    def is_configured(self) -> bool:
        """是否配置了个人数据所需凭据（token 或账号密码）。"""
        return bool(self.token_env or self.has_password_credentials or self._token)

    @property
    def auth_source(self) -> str:
        if self.token_env:
            return "token"
        if self.has_password_credentials:
            return "password"
        if self._token:
            return "cached_token"
        return "none"

    def status(self) -> dict:
        exp = self._exp or 0
        return {
            "mode": "authenticated" if self.is_configured else "public",
            "authSource": self.auth_source,
            "username": self.username or None,
            "hasToken": self.has_token,
            "tokenExpiresAt": (datetime.fromtimestamp(exp).strftime("%Y-%m-%d %H:%M:%S")
                               if exp else None),
            "publicDataAvailable": True,
            "personalDataAvailable": self.is_configured,
            "hint": ("个人数据工具可用。" if self.is_configured else
                     "未配置凭据，仅公开数据可用。如需个人数据，请设置 "
                     "IDATAFIELD_TOKEN 或 IDATAFIELD_USERNAME/IDATAFIELD_PASSWORD。"),
        }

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
        if self.token_env:
            return  # 显式 token 优先，不读缓存
        try:
            data = json.loads(_cache_path().read_text(encoding="utf-8"))
            if data.get("username") == self.username and data.get("access_token"):
                self._token = data["access_token"]
                self._exp = _jwt_exp(self._token)
                self._loaded_from_cache = True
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
        if not self.has_password_credentials:
            raise AuthError(
                "未配置登录凭据。请设置环境变量 IDATAFIELD_TOKEN，或同时设置 "
                "IDATAFIELD_USERNAME 与 IDATAFIELD_PASSWORD（平台登录手机号/用户名与密码）。")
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
        self._loaded_from_cache = False
        self._save_cache()
        return token

    def get_token(self, force: bool = False) -> str:
        now = time.time()
        # 1) 显式 token
        if self.token_env:
            valid = (self._exp == 0) or (self._exp - 60 > now)
            if not force and valid:
                return self.token_env
            if self.has_password_credentials:
                return self.login()
            raise AuthError(
                "IDATAFIELD_TOKEN 已失效或过期。请更新环境变量 IDATAFIELD_TOKEN，"
                "或改配 IDATAFIELD_USERNAME/IDATAFIELD_PASSWORD 以自动登录。")
        # 2) 缓存 token / 3) 账号密码登录
        if not force and self._token and self._exp - 60 > now:
            return self._token
        return self.login()

    # ---- 运行时凭据配置（供 MCP 工具调用，无需重启） ----
    def set_token(self, token: str) -> None:
        """运行时切换为 token 模式。"""
        self.token_env = (token or "").strip()
        self.username = ""
        self.password = ""
        self._token = None
        self._exp = _jwt_exp(self.token_env) if self.token_env else 0.0
        self._loaded_from_cache = False

    def set_password(self, username: str, password: str) -> None:
        """运行时切换为账号密码模式。"""
        self.username = (username or "").strip()
        self.password = password or ""
        self.token_env = ""
        self._token = None
        self._exp = 0.0
        self._loaded_from_cache = False

    def clear(self) -> None:
        """清除运行时凭据并删除本地 token 缓存。"""
        self.token_env = ""
        self.username = ""
        self.password = ""
        self._token = None
        self._exp = 0.0
        self._loaded_from_cache = False
        try:
            _cache_path().unlink(missing_ok=True)
        except Exception:
            pass

    def auth_headers(self) -> dict:
        h = self.client_headers()
        h["Authorization"] = "Bearer " + self.get_token()
        return h

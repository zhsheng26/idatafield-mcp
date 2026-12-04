"""HTTP API 客户端：客户端头注入、错误映射、分页助手、TTL 缓存。"""
from __future__ import annotations

import threading
import time

import httpx

from .auth import AuthManager, AuthError
from .constants import BASE_URL


class ApiError(RuntimeError):
    def __init__(self, message: str, code=None):
        super().__init__(message)
        self.code = code


class TTLCache:
    def __init__(self, ttl: float = 600.0):
        self.ttl = ttl
        self._d: dict = {}
        self._lock = threading.Lock()

    def get(self, key):
        with self._lock:
            item = self._d.get(key)
            if item and item[0] > time.time():
                return item[1]
            self._d.pop(key, None)
            return None

    def set(self, key, value):
        with self._lock:
            self._d[key] = (time.time() + self.ttl, value)


class ApiClient:
    def __init__(self, auth: AuthManager | None = None, base_url: str = BASE_URL):
        self.auth = auth or AuthManager()
        self.base_url = base_url.rstrip("/")
        self.cache = TTLCache()
        self._http = httpx.Client(timeout=40, headers={"User-Agent": "Mozilla/5.0"})

    # ---- 底层请求 ----
    def _request(self, method: str, path: str, *, json_body=None, params=None,
                 authed: bool = False, _retry: int = 1):
        headers = self.auth.client_headers()
        if authed:
            try:
                headers["Authorization"] = "Bearer " + self.auth.get_token()
            except AuthError as e:
                raise ApiError(str(e)) from e
        url = self.base_url + path
        try:
            r = self._http.request(method, url, json=json_body, params=params,
                                   headers=headers)
        except httpx.HTTPError as e:
            raise ApiError(f"网络请求失败：{e}") from e
        try:
            data = r.json()
        except Exception:
            raise ApiError(f"响应非 JSON（HTTP {r.status_code}）：{r.text[:120]}")
        code = data.get("code")
        if code == 200:
            return data.get("data")
        msg = data.get("msg") or "未知错误"
        # token 失效 -> 强制重登一次
        if authed and code in (401, 400001) and ("令牌" in msg or "token" in msg.lower()):
            if _retry > 0 and self.auth.has_password_credentials:
                self.auth.get_token(force=True)
                return self._request(method, path, json_body=json_body,
                                     params=params, authed=True, _retry=_retry - 1)
            raise ApiError("登录态失效：" + msg + " 请检查 IDATAFIELD_TOKEN 或 IDATAFIELD_USERNAME/PASSWORD 配置。", code)
        if code == 500 and _retry > 0:
            time.sleep(0.6)
            return self._request(method, path, json_body=json_body, params=params,
                                 authed=authed, _retry=_retry - 1)
        raise ApiError(f"接口返回错误（code={code}）：{msg}", code)

    def get(self, path, *, params=None, authed=False, cache_key=None):
        if cache_key:
            hit = self.cache.get(cache_key)
            if hit is not None:
                return hit
        data = self._request("GET", path, params=params, authed=authed)
        if cache_key:
            self.cache.set(cache_key, data)
        return data

    def post(self, path, body, *, authed=False, cache_key=None):
        if cache_key:
            hit = self.cache.get(cache_key)
            if hit is not None:
                return hit
        data = self._request("POST", path, json_body=body, authed=authed)
        if cache_key:
            self.cache.set(cache_key, data)
        return data

    # ---- 分页 ----
    def fetch_all(self, path, base_body, *, authed=False, page_size=100,
                  max_pages=50, records_key=None):
        out, pn = [], 1
        while pn <= max_pages:
            body = dict(base_body)
            body["pageNum"] = pn
            body["pageSize"] = page_size
            data = self.post(path, body, authed=authed) or {}
            if records_key:
                recs = data.get(records_key) or []
            else:
                recs = data.get("records") or data.get("list") or []
            out.extend(recs)
            total = data.get("total") or 0
            if not recs or pn * page_size >= total:
                break
            pn += 1
        return out

    def close(self):
        self._http.close()



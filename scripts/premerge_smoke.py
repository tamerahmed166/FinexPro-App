#!/usr/bin/env python3
"""
Pre-merge smoke checks (Day 4).

Usage:
  python scripts/premerge_smoke.py

Optional env vars:
  SMOKE_BASE_URL=http://127.0.0.1:8000
  SMOKE_USERNAME=admin
  SMOKE_PASSWORD=admin123

Flags:
  --skip-api     Skip API smoke checks
  --skip-build   Skip frontend build check
"""

from __future__ import annotations

import http.cookiejar
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request


BASE_URL = os.getenv("SMOKE_BASE_URL", "http://127.0.0.1:8000")
API_BASE = f"{BASE_URL}/api/v1"
USERNAME = os.getenv("SMOKE_USERNAME", "admin")
PASSWORD = os.getenv("SMOKE_PASSWORD", "admin123")

# يجب أن يطابق backend.core.config.Settings.REFRESH_COOKIE_NAME
REFRESH_COOKIE_NAME = os.getenv("SMOKE_REFRESH_COOKIE_NAME", "finexpro_refresh")


def _cookie_refresh_value(cj: http.cookiejar.CookieJar) -> str | None:
    for c in cj:
        if c.name == REFRESH_COOKIE_NAME:
            return c.value
    return None


def _request(
    method: str,
    path: str,
    token: str | None = None,
    params: dict | None = None,
    body: dict | None = None,
    opener: urllib.request.OpenerDirector | None = None,
):
    url = f"{API_BASE}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"

    headers = {}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    o = opener or urllib.request.build_opener()
    try:
        with o.open(req, timeout=10) as resp:
            payload = resp.read().decode("utf-8")
            parsed = json.loads(payload) if payload else {}
            return resp.status, parsed
    except urllib.error.HTTPError as e:
        payload = e.read().decode("utf-8")
        try:
            parsed = json.loads(payload) if payload else {}
        except json.JSONDecodeError:
            parsed = {"raw": payload}
        return e.code, parsed


def check_api():
    print("== API smoke ==")
    health_url = f"{BASE_URL}/health"
    try:
        with urllib.request.urlopen(health_url, timeout=5) as resp:
            if resp.status != 200:
                raise RuntimeError(f"health status {resp.status}")
    except Exception as exc:
        raise RuntimeError(f"Backend not reachable on {health_url}: {exc}")

    status, _ = _request("GET", "/dashboard/stats")
    if status not in (401, 403):
        raise RuntimeError(f"Expected dashboard/stats unauth to be 401/403, got {status}")

    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    status, data = _request(
        "POST",
        "/auth/login",
        params={"username": USERNAME, "password": PASSWORD},
        opener=opener,
    )
    if status != 200 or "access_token" not in data:
        raise RuntimeError(f"Login failed for smoke user '{USERNAME}': {status} {data}")
    if data.get("refresh_token"):
        raise RuntimeError("Login JSON must not expose refresh_token when using HttpOnly cookie")
    rt1 = _cookie_refresh_value(cj)
    if not rt1:
        raise RuntimeError("Login did not set refresh cookie")

    token = data["access_token"]

    ref_st, ref_data = _request("POST", "/auth/refresh", body={}, opener=opener)
    if ref_st != 200 or "access_token" not in ref_data:
        raise RuntimeError(f"/auth/refresh failed: {ref_st} {ref_data}")
    if ref_data.get("refresh_token"):
        raise RuntimeError("Refresh JSON must not expose refresh_token when rotating with cookie")
    token = ref_data["access_token"]
    rt2 = _cookie_refresh_value(cj)
    if not rt2 or rt2 == rt1:
        raise RuntimeError("Refresh did not rotate cookie as expected")

    bare = urllib.request.build_opener()
    old_rotated_st, _ = _request("POST", "/auth/refresh", body={"refresh_token": rt1}, opener=bare)
    if old_rotated_st == 200:
        raise RuntimeError("Expected rotated refresh token (body) to be rejected")

    for path in ("/dashboard/overview", "/cheque-books", "/banks"):
        s, _ = _request("GET", path, token=token)
        if s != 200:
            raise RuntimeError(f"Expected {path} to return 200 with auth, got {s}")

    unauth_logout, _ = _request("POST", "/auth/logout")
    if unauth_logout not in (401, 403):
        raise RuntimeError(f"Expected /auth/logout unauth to be 401/403, got {unauth_logout}")

    auth_logout, _ = _request("POST", "/auth/logout", token=token)
    if auth_logout != 200:
        raise RuntimeError(f"Expected /auth/logout auth to be 200, got {auth_logout}")

    post_logout_refresh, _ = _request("POST", "/auth/refresh", body={"refresh_token": rt2}, opener=bare)
    if post_logout_refresh == 200:
        raise RuntimeError("Expected /auth/refresh after logout to fail")

    print("API smoke passed.")


def check_frontend_build():
    print("== Frontend build smoke ==")
    npm_bin = "npm.cmd" if os.name == "nt" else "npm"
    cmd = [npm_bin, "run", "build"]
    subprocess.run(cmd, cwd="finexpro-frontend", check=True)
    print("Frontend build smoke passed.")


def main():
    args = set(sys.argv[1:])
    skip_api = "--skip-api" in args
    skip_build = "--skip-build" in args

    if not skip_api:
        check_api()
    if not skip_build:
        check_frontend_build()

    print("All requested pre-merge smoke checks passed.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"Command failed: {exc}", file=sys.stderr)
        sys.exit(exc.returncode or 1)
    except Exception as exc:
        print(f"Smoke failed: {exc}", file=sys.stderr)
        sys.exit(1)

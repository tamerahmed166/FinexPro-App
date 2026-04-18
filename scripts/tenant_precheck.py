#!/usr/bin/env python3
"""
Day 5: Multi-company tenant isolation pre-check.

Usage:
  python scripts/tenant_precheck.py

Optional env vars:
  TENANT_CHECK_BASE_URL=http://127.0.0.1:8000
  TENANT_CHECK_ADMIN_USER=admin
  TENANT_CHECK_ADMIN_PASS=admin123

Exit code:
  0 => all checks passed
  1 => one or more checks failed
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.getenv("TENANT_CHECK_BASE_URL", "http://127.0.0.1:8000")
API_BASE = f"{BASE_URL}/api/v1"
SEED_ADMIN_USER = os.getenv("TENANT_CHECK_ADMIN_USER", "admin")
SEED_ADMIN_PASS = os.getenv("TENANT_CHECK_ADMIN_PASS", "admin123")


def _request(method: str, path: str, token: str | None = None, params: dict | None = None, body: dict | None = None):
    url = f"{API_BASE}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    data = None
    headers = {}
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = resp.read().decode("utf-8")
            return resp.status, (json.loads(payload) if payload else {})
    except urllib.error.HTTPError as e:
        payload = e.read().decode("utf-8")
        try:
            body_data = json.loads(payload) if payload else {}
        except json.JSONDecodeError:
            body_data = {"raw": payload}
        return e.code, body_data


def _assert(name: str, condition: bool, details: str = ""):
    status = "PASS" if condition else "FAIL"
    msg = f"[{status}] {name}"
    if details:
        msg += f" :: {details}"
    print(msg)
    return condition


def _login(username: str, password: str):
    status, data = _request("POST", "/auth/login", params={"username": username, "password": password})
    if status == 200 and "access_token" in data:
        return True, data["access_token"], data
    return False, None, {"status": status, "data": data}


def main() -> int:
    # 0) Health
    try:
        with urllib.request.urlopen(f"{BASE_URL}/health", timeout=5) as resp:
            if resp.status != 200:
                print(f"[FAIL] Health check returned {resp.status}")
                return 1
    except Exception as exc:
        print(f"[FAIL] Backend health unreachable: {exc}")
        return 1

    checks_ok = []
    suffix = str(int(time.time()))

    # 1) Tenant A login
    ok_a, token_a, info_a = _login(SEED_ADMIN_USER, SEED_ADMIN_PASS)
    checks_ok.append(_assert("Tenant A seed admin login", ok_a, str(info_a)))
    if not ok_a:
        return 1

    # 2) Tenant B register + login
    tenant_b_user = f"tenantb_admin_{suffix}"
    tenant_b_pass = "Pass1234!"
    reg_payload = {
        "company_name": f"Tenant Check Co {suffix}",
        "tax_id": f"TENANT-CHECK-{suffix}",
        "username": tenant_b_user,
        "password": tenant_b_pass,
        "email": f"{tenant_b_user}@example.com",
        "full_name": f"Tenant B Admin {suffix}",
    }
    reg_status, reg_data = _request("POST", "/auth/register", body=reg_payload)
    checks_ok.append(_assert("Tenant B registration", reg_status in (200, 201), f"{reg_status} {reg_data}"))
    if reg_status not in (200, 201):
        return 1

    ok_b, token_b, info_b = _login(tenant_b_user, tenant_b_pass)
    checks_ok.append(_assert("Tenant B admin login", ok_b, str(info_b)))
    if not ok_b:
        return 1

    # 3) Create tenant A resources
    bank_status, bank_data = _request(
        "POST",
        "/banks",
        token=token_a,
        params={"name": f"TenantABank-{suffix}", "code": f"A{suffix[-4:]}"},
    )
    checks_ok.append(_assert("Tenant A create bank", bank_status == 200, f"{bank_status} {bank_data}"))
    if bank_status != 200:
        return 1
    bank_id = int(bank_data["id"])

    supplier_status, supplier_data = _request(
        "POST",
        "/suppliers",
        token=token_a,
        body={
            "name": f"TenantASupplier-{suffix}",
            "tax_number": f"TAX-{suffix[-8:]}",
            "opening_balance": 0,
        },
    )
    checks_ok.append(_assert("Tenant A create supplier", supplier_status == 200, f"{supplier_status} {supplier_data}"))
    if supplier_status != 200:
        return 1
    supplier_id = int(supplier_data["id"])

    book_status, book_data = _request(
        "POST",
        "/cheque-books",
        token=token_a,
        params={
            "bank_id": bank_id,
            "book_name": f"BookA-{suffix}",
            "start_number": 7000,
            "end_number": 7100,
        },
    )
    checks_ok.append(_assert("Tenant A create cheque-book", book_status == 200, f"{book_status} {book_data}"))
    if book_status != 200:
        return 1
    book_id = int(book_data["id"])

    cheque_status, cheque_data = _request(
        "POST",
        "/cheques",
        token=token_a,
        params={
            "bank_id": bank_id,
            "supplier_id": supplier_id,
            "amount": 250,
            "issue_date": time.strftime("%Y-%m-%d"),
            "cheque_book_id": book_id,
        },
    )
    checks_ok.append(_assert("Tenant A create cheque", cheque_status == 200, f"{cheque_status} {cheque_data}"))
    if cheque_status != 200:
        return 1
    cheque_id = int(cheque_data["id"])

    # 4) Cross-tenant negative checks
    bank_update_status, _ = _request(
        "PUT",
        f"/banks/{bank_id}",
        token=token_b,
        body={"name": "CrossTenantEdit", "code": "X-FAIL"},
    )
    checks_ok.append(_assert("Tenant B cannot update Tenant A bank", bank_update_status == 404, f"status={bank_update_status}"))

    ledger_status, _ = _request("GET", f"/suppliers/{supplier_id}/ledger", token=token_b)
    checks_ok.append(_assert("Tenant B cannot read Tenant A supplier ledger", ledger_status == 404, f"status={ledger_status}"))

    book_update_status, _ = _request(
        "PUT",
        f"/cheque-books/{book_id}",
        token=token_b,
        params={
            "bank_id": bank_id,
            "book_name": "CrossTenantBookEdit",
            "start_number": 7000,
            "end_number": 7101,
        },
    )
    checks_ok.append(_assert("Tenant B cannot update Tenant A cheque-book", book_update_status == 404, f"status={book_update_status}"))

    cheque_pdf_status, _ = _request("GET", f"/cheques/{cheque_id}/pdf", token=token_b)
    checks_ok.append(_assert("Tenant B cannot read Tenant A cheque PDF", cheque_pdf_status == 404, f"status={cheque_pdf_status}"))

    # 5) Summary
    passed = sum(1 for x in checks_ok if x)
    total = len(checks_ok)
    print(f"\nTenant pre-check result: {passed}/{total} checks passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

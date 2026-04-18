import json
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request


BASE_URL = "http://127.0.0.1:8000"
API_BASE = f"{BASE_URL}/api/v1"


def _request(method: str, path: str, token: str = None, params: dict = None, body: dict = None):
    url = f"{API_BASE}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"

    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            payload = resp.read().decode("utf-8")
            return resp.status, json.loads(payload) if payload else {}
    except urllib.error.HTTPError as e:
        payload = e.read().decode("utf-8")
        try:
            data = json.loads(payload) if payload else {}
        except json.JSONDecodeError:
            data = {"raw": payload}
        return e.code, data


class TestApiSecurityIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/health", timeout=3) as resp:
                if resp.status != 200:
                    raise RuntimeError("health check failed")
        except Exception:
            raise unittest.SkipTest("API server is not running on 127.0.0.1:8000")

    def _login(self, username: str, password: str, company_code=None):
        params = {"username": username, "password": password}
        if company_code:
            params["company_code"] = company_code
        status, data = _request("POST", "/auth/login", params=params)
        self.assertEqual(status, 200, msg=f"login failed for {username}: {data}")
        self.assertIn("access_token", data)
        return data["access_token"]

    def _register_company_admin(self, suffix: str):
        payload = {
            "company_name": f"Security Company {suffix}",
            "tax_id": f"TIN-{suffix}",
            "username": f"admin_{suffix}",
            "password": "Pass1234!",
            "email": f"admin_{suffix}@example.com",
            "full_name": f"Admin {suffix}",
        }
        status, data = _request("POST", "/auth/register", body=payload)
        self.assertIn(status, (200, 201), msg=f"register failed: {data}")
        return payload["username"], payload["password"], data.get("company_code")

    def test_logout_requires_authentication(self):
        unauth_status, _ = _request("POST", "/auth/logout")
        self.assertIn(unauth_status, (401, 403))

        token = self._login("admin", "admin123")
        auth_status, auth_data = _request("POST", "/auth/logout", token=token)
        self.assertEqual(auth_status, 200, msg=f"logout with token failed: {auth_data}")
        self.assertIn("message", auth_data)

    def test_platform_bootstrap_status_requires_authentication(self):
        unauth_status, _ = _request("GET", "/platform/bootstrap-status")
        self.assertIn(unauth_status, (401, 403))

        token = self._login("admin", "admin123")
        auth_status, auth_data = _request("GET", "/platform/bootstrap-status", token=token)
        self.assertEqual(auth_status, 200, msg=f"bootstrap-status with token failed: {auth_data}")
        self.assertIn("needs_bootstrap", auth_data)

    def test_cross_tenant_ownership_and_rbac(self):
        # Existing seeded admin (tenant A)
        tenant_a_token = self._login("admin", "admin123")

        # Create tenant B admin via registration
        suffix = str(int(time.time()))
        tenant_b_user, tenant_b_pass, tenant_b_code = self._register_company_admin(suffix)
        tenant_b_token = self._login(tenant_b_user, tenant_b_pass, tenant_b_code)

        # Tenant A creates a bank and supplier
        bank_status, bank_data = _request(
            "POST",
            "/banks",
            token=tenant_a_token,
            params={"name": f"BankA-{suffix}", "code": f"A{suffix[-4:]}"},
        )
        self.assertEqual(bank_status, 200, msg=f"bank create failed: {bank_data}")
        bank_id = bank_data["id"]

        supplier_status, supplier_data = _request(
            "POST",
            "/suppliers",
            token=tenant_a_token,
            body={
                "name": f"SupplierA-{suffix}",
                "tax_number": f"TAX-{suffix[-8:]}",
                "opening_balance": 0,
            },
        )
        self.assertEqual(supplier_status, 200, msg=f"supplier create failed: {supplier_data}")
        supplier_id = supplier_data["id"]

        # Tenant B must not update tenant A bank
        denied_bank_status, _ = _request(
            "PUT",
            f"/banks/{bank_id}",
            token=tenant_b_token,
            body={"name": "Hacked", "code": "HACK"},
        )
        self.assertEqual(denied_bank_status, 404)

        # Tenant B must not read tenant A supplier ledger by id
        denied_ledger_status, _ = _request("GET", f"/suppliers/{supplier_id}/ledger", token=tenant_b_token)
        self.assertEqual(denied_ledger_status, 404)

        # Tenant A creates cheque-book and cheque; tenant B must not access by id
        book_status, book_data = _request(
            "POST",
            "/cheque-books",
            token=tenant_a_token,
            params={
                "bank_id": bank_id,
                "book_name": f"BookA-{suffix}",
                "start_number": 7000,
                "end_number": 7100,
            },
        )
        self.assertEqual(book_status, 200, msg=f"book create failed: {book_data}")
        book_id = book_data["id"]

        cheque_status, cheque_data = _request(
            "POST",
            "/cheques",
            token=tenant_a_token,
            params={
                "bank_id": bank_id,
                "supplier_id": supplier_id,
                "amount": 500,
                "issue_date": time.strftime("%Y-%m-%d"),
                "cheque_book_id": book_id,
            },
        )
        self.assertEqual(cheque_status, 200, msg=f"cheque create failed: {cheque_data}")
        cheque_id = cheque_data["id"]

        denied_book_update, _ = _request(
            "PUT",
            f"/cheque-books/{book_id}",
            token=tenant_b_token,
            params={
                "bank_id": bank_id,
                "book_name": "OtherTenantEdit",
                "start_number": 7000,
                "end_number": 7101,
            },
        )
        self.assertEqual(denied_book_update, 404)

        denied_cheque_update, _ = _request(
            "PUT",
            f"/cheques/{cheque_id}",
            token=tenant_b_token,
            params={
                "bank_id": bank_id,
                "supplier_id": supplier_id,
                "amount": 777,
                "issue_date": time.strftime("%Y-%m-%d"),
                "status": "Issued",
            },
        )
        self.assertEqual(denied_cheque_update, 404)

        denied_cheque_pdf, _ = _request("GET", f"/cheques/{cheque_id}/pdf", token=tenant_b_token)
        self.assertEqual(denied_cheque_pdf, 404)

        # Tenant B admin creates a viewer user
        viewer_name = f"viewer_{suffix[-6:]}"
        viewer_create_status, viewer_data = _request(
            "POST",
            "/users",
            token=tenant_b_token,
            params={
                "username": viewer_name,
                "password": "Pass1234!",
                "full_name": "Viewer User",
                "role_id": 3,
            },
        )
        self.assertEqual(viewer_create_status, 200, msg=f"viewer create failed: {viewer_data}")

        viewer_token = self._login(viewer_name, "Pass1234!", tenant_b_code)
        reports_status, _ = _request("GET", "/reports/cheques", token=viewer_token)
        self.assertEqual(reports_status, 403)

        # Non-admin viewer must not manage users
        denied_manage_status, _ = _request(
            "POST",
            "/users",
            token=viewer_token,
            params={
                "username": f"nested_{suffix[-5:]}",
                "password": "Pass1234!",
                "full_name": "Nested User",
                "role_id": 3,
            },
        )
        self.assertEqual(denied_manage_status, 403)

    def test_duplicate_username_requires_company_code(self):
        """نفس اسم المستخدم في شركتين — بدون رمز المؤسسة يُرفض الدخول إن وُجد أكثر من حساب."""
        suffix = f"{int(time.time())}d"
        u = f"sameuser_{suffix}"
        p = "Pass1234!"
        payload_a = {
            "company_name": f"CoA {suffix}",
            "tax_id": f"TINA-{suffix}",
            "username": u,
            "password": p,
            "email": f"a_{suffix}@ex.com",
            "full_name": "Admin A",
        }
        payload_b = {
            "company_name": f"CoB {suffix}",
            "tax_id": f"TINB-{suffix}",
            "username": u,
            "password": p,
            "email": f"b_{suffix}@ex.com",
            "full_name": "Admin B",
        }
        st_a, data_a = _request("POST", "/auth/register", body=payload_a)
        st_b, data_b = _request("POST", "/auth/register", body=payload_b)
        self.assertIn(st_a, (200, 201), msg=data_a)
        self.assertIn(st_b, (200, 201), msg=data_b)
        code_a = data_a.get("company_code")
        code_b = data_b.get("company_code")
        self.assertTrue(code_a and code_b, msg="company_code must be returned on register")
        self.assertNotEqual(code_a, code_b)

        st_no, _ = _request("POST", "/auth/login", params={"username": u, "password": p})
        self.assertEqual(st_no, 401)

        st_la, login_a = _request(
            "POST",
            "/auth/login",
            params={"username": u, "password": p, "company_code": code_a},
        )
        st_lb, login_b = _request(
            "POST",
            "/auth/login",
            params={"username": u, "password": p, "company_code": code_b},
        )
        self.assertEqual(st_la, 200, msg=login_a)
        self.assertEqual(st_lb, 200, msg=login_b)
        self.assertEqual(login_a["user"]["company_id"], data_a["company_id"])
        self.assertEqual(login_b["user"]["company_id"], data_b["company_id"])
        self.assertNotEqual(login_a["user"]["company_id"], login_b["user"]["company_id"])


if __name__ == "__main__":
    unittest.main()

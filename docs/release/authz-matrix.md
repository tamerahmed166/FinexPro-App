# Authorization Matrix (Day 2)

Last updated: 2026-04-15  
Source: `backend/api/v1/endpoints/*.py` + router prefixes in `backend/api/v1/api.py`

## Legend

- `Public`: no token required
- `Authenticated`: requires valid bearer token
- `Role(...)`: role-based guard
- `PlatformAdmin`: requires platform admin explicitly
- `Tenant DB`: endpoint uses `get_db` (company-scoped DB session)
- `Registry DB`: endpoint uses `get_registry_db`

## Auth (`/api/v1/auth`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| POST | `/auth/login` | Public | Registry DB |
| POST | `/auth/register` | Public | Registry DB |
| POST | `/auth/logout` | Public | No DB access |

## Platform (`/api/v1/platform`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/platform/bootstrap-status` | Public | Registry DB |
| POST | `/platform/bootstrap` | Authenticated (company `admin` + one-time bootstrap checks in handler) | Registry DB |
| GET | `/platform/companies` | PlatformAdmin | Registry DB |
| POST | `/platform/companies` | PlatformAdmin | Registry DB |
| PATCH | `/platform/companies/{company_id}` | PlatformAdmin | Registry DB |
| DELETE | `/platform/companies/{company_id}` | PlatformAdmin | Registry DB |
| GET | `/platform/users` | PlatformAdmin | Registry DB |
| POST | `/platform/users` | PlatformAdmin | Registry DB |
| PUT | `/platform/users/{user_id}` | PlatformAdmin | Registry DB |
| DELETE | `/platform/users/{user_id}` | PlatformAdmin | Registry DB |

## Utils (`/api/v1/utils`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/utils/amount-words` | Authenticated | No DB access |

## Banks (`/api/v1/banks`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/banks` | Authenticated | Tenant DB |
| POST | `/banks` | Role(admin, manager) | Tenant DB |
| PUT | `/banks/{bank_id}` | Role(admin, manager) | Tenant DB |
| DELETE | `/banks/{bank_id}` | Role(admin, manager) | Tenant DB |
| GET | `/banks/{bank_id}/ledger` | Authenticated | Tenant DB |
| POST | `/banks/{bank_id}/cash-flows` | Role(admin, manager) | Tenant DB |
| DELETE | `/banks/{bank_id}/cash-flows/{flow_id}` | Role(admin, manager) | Tenant DB |

## Suppliers (`/api/v1/suppliers`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/suppliers` | Authenticated | Tenant DB |
| POST | `/suppliers` | Role(admin, manager) | Tenant DB |
| PUT | `/suppliers/{supplier_id}` | Role(admin, manager) | Tenant DB |
| DELETE | `/suppliers/{supplier_id}` | Role(admin, manager) | Tenant DB |
| GET | `/suppliers/{supplier_id}/ledger` | Authenticated | Tenant DB |
| GET | `/suppliers/{supplier_id}/invoices` | Authenticated | Tenant DB |
| POST | `/suppliers/{supplier_id}/invoices` | Role(admin, manager) | Tenant DB |
| GET | `/suppliers/{supplier_id}/payments` | Authenticated | Tenant DB |
| POST | `/suppliers/{supplier_id}/payments` | Role(admin, manager) | Tenant DB |

## Cheques (`/api/v1/cheques`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/cheques` | Authenticated | Tenant DB |
| POST | `/cheques` | Role(admin, manager) | Tenant DB |
| PUT | `/cheques/{cheque_id}` | Role(admin, manager) | Tenant DB |
| DELETE | `/cheques/{cheque_id}` | Role(admin, manager) | Tenant DB |
| GET | `/cheques/{cheque_id}/pdf` | Authenticated | Tenant DB |

## Cheque Books (`/api/v1/cheque-books`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/cheque-books` | Authenticated | Tenant DB |
| POST | `/cheque-books` | Role(admin, manager) | Tenant DB |
| PUT | `/cheque-books/{book_id}` | Role(admin, manager) | Tenant DB |
| DELETE | `/cheque-books/{book_id}` | Role(admin, manager) | Tenant DB |

## Dashboard (`/api/v1/dashboard`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/dashboard/stats` | Authenticated | Tenant DB |
| GET | `/dashboard/overview` | Authenticated | Tenant DB |
| GET | `/dashboard/recent-cheques` | Authenticated | Tenant DB |
| GET | `/dashboard/recent-activity` | Authenticated | Tenant DB |

## Reports (`/api/v1/reports`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/reports/summary` | Role(admin, manager) | Tenant DB |
| GET | `/reports/cheques` | Role(admin, manager) | Tenant DB |
| GET | `/reports/by-bank` | Role(admin, manager) | Tenant DB |
| GET | `/reports/by-supplier` | Role(admin, manager) | Tenant DB |
| GET | `/reports/audit` | Role(admin, manager) | Tenant DB |

## Users (`/api/v1/users`)

| Method | Path | Access guard | Data scope |
|---|---|---|---|
| GET | `/users` | Role(admin) | Registry DB (filtered by `company_id`) |
| POST | `/users` | Role(admin) | Registry DB (write with `company_id`) |
| PUT | `/users/{user_id}` | Role(admin) | Registry DB (filtered by `company_id`) |
| DELETE | `/users/{user_id}` | Role(admin) | Registry DB (filtered by `company_id`) |

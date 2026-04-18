# Smoke Tests (Pre-Merge Gate)

Last updated: 2026-04-15

## Goal

Provide a single command for quick pre-merge confidence:

- API auth/authorization sanity
- Critical authenticated endpoints sanity
- Frontend production build sanity

## Single Command

Run from repo root:

```bash
python scripts/premerge_smoke.py
```

## What It Checks

### API checks

1. `/health` is reachable.
2. Unauthorized access to `/api/v1/dashboard/stats` is blocked (`401/403`).
3. Login works with smoke credentials.
4. Authenticated access works for:
   - `/api/v1/dashboard/overview`
   - `/api/v1/cheque-books`
   - `/api/v1/banks`
5. `POST /api/v1/auth/logout`:
   - blocked without token (`401/403`)
   - works with token (`200`)

### Frontend checks

- Runs `npm run build` in `finexpro-frontend`.

## Prerequisites

- Backend running locally (default `http://127.0.0.1:8000`).
- Frontend dependencies installed.
- Smoke user exists.

## Optional Environment Variables

- `SMOKE_BASE_URL` (default: `http://127.0.0.1:8000`)
- `SMOKE_USERNAME` (default: `admin`)
- `SMOKE_PASSWORD` (default: `admin123`)

Example:

```bash
SMOKE_BASE_URL=http://127.0.0.1:8000 SMOKE_USERNAME=admin SMOKE_PASSWORD=admin123 python scripts/premerge_smoke.py
```

## Optional Flags

- `--skip-api`   Skip API checks
- `--skip-build` Skip frontend build check

Examples:

```bash
python scripts/premerge_smoke.py --skip-build
python scripts/premerge_smoke.py --skip-api
```

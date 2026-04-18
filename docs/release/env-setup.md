# Environment Setup (Day 6)

Last updated: 2026-04-16

## Goal

Standardize runtime configuration for dev/staging/production and fail fast on invalid production env.

## Files

- `backend/.env.example` (development template)
- `backend/.env.production.example` (production template)
- Existing server-specific template: `backend/.env.vps.example`

## Required Variables

- `DATABASE_URL`
- `SECRET_KEY`
- `CORS_ORIGINS`

Also used:

- `ENVIRONMENT` (`development` or `production`)
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`

## Startup Validation Behavior

Runtime checks were added in backend startup:

- Function: `validate_runtime_settings()` in `backend/core/config.py`
- Called from `backend/main.py` during lifespan startup

### In development

- Allows SQLite and wildcard CORS (`*`) but prints warnings.

### In production

Startup is blocked if any of the following is true:

1. `DATABASE_URL` is missing
2. `DATABASE_URL` uses SQLite
3. `SECRET_KEY` is missing
4. `SECRET_KEY` is default value
5. `SECRET_KEY` length < 32
6. `CORS_ORIGINS` is missing
7. `CORS_ORIGINS` contains `*`
8. `ACCESS_TOKEN_EXPIRE_MINUTES <= 0`

## Recommended Setup Steps

1. Copy env template:

```bash
cp backend/.env.example backend/.env
```

2. For production:

```bash
cp backend/.env.production.example backend/.env
```

3. Fill real values for `DATABASE_URL`, `SECRET_KEY`, and `CORS_ORIGINS`.

4. Start backend and verify no `[config-error]` logs appear.

## Notes

- Do not commit real `.env` files.
- Keep `CORS_ORIGINS` strict in production.
- Prefer PostgreSQL + backup strategy for production deployments.

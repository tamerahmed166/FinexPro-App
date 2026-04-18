# Authorization Gap Report (Day 2)

Last updated: 2026-04-15  
Scope: authz posture only (not full penetration/security test)

## Executive Summary

- Role guards are present on most write operations.
- Tenant endpoints use `get_db`, which is company-scoped by dependency design.
- Main gaps are around public/auth semantics and production-hardening details.

## High Priority Gaps

1. `POST /api/v1/auth/logout` does not invalidate token family.
   - **Risk:** Session/token remains valid on server side (if stolen token exists).
   - **Status:** `Auth required` applied on 2026-04-15 (Day 3 quick fix).
   - **Recommendation:** implement refresh-token revoke/blacklist strategy.

2. Reports module has no explicit `company_id` filters in queries.
   - **Current state:** mitigated by tenant DB session (`get_db`).
   - **Risk (future):** during PostgreSQL migration to shared DB model, cross-tenant leakage risk can reappear.
   - **Recommendation:** add explicit company scoping in report queries now, or enforce schema-level tenant isolation in DB design docs.

## Medium Priority Gaps

1. `GET /api/v1/platform/bootstrap-status` exposure.
   - **Status:** `Auth required` applied on 2026-04-15 (Day 3 quick fix).
   - **Residual recommendation:** keep rate limiting and avoid exposing unnecessary metadata.

2. `POST /api/v1/platform/bootstrap` uses `get_current_user` plus in-handler checks.
   - **Risk:** policy is correct but implicit; easier to regress over time.
   - **Recommendation:** extract dedicated dependency for bootstrap eligibility and centralize policy.

3. Users endpoints rely on `Role(admin)` where `require_roles` allows platform admin bypass globally.
   - **Risk:** accidental access paths if `_reject_platform_admin` checks are removed later.
   - **Recommendation:** keep `_reject_platform_admin` mandatory tests and add regression tests.

## Low Priority Improvements

1. Add endpoint-level permission documentation in OpenAPI descriptions.
2. Add standardized audit logging for create/update/delete endpoints.
3. Add authz integration tests matrix:
   - viewer denied writes
   - manager denied admin-only
   - admin allowed company-scoped writes
   - platform-admin constraints on operational routes

## Suggested Next Actions (Day 3 input)

1. Harden `/auth/logout` behavior and design refresh-token revocation.
2. Decide tenant model for PostgreSQL migration and codify report scoping rule.
3. Add authz tests for:
   - platform bootstrap routes
   - users routes with platform-admin edge cases
4. Add rate limiting on public auth/platform bootstrap status endpoints.

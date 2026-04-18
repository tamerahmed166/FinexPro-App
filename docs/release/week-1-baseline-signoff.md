# Week 1 Baseline Sign-Off

Date: 2026-04-16  
Release owner: Codex assistant (implementation) / Project owner (approval)  
Environment tested: Local Windows (`127.0.0.1:8000`) + frontend production build

## 1) Baseline Summary

- Core flow checklist status: `PARTIAL PASS` (API/security and tenant checks passed; full UI manual suite pending)
- UI freeze policy acknowledged: `YES`
- Must-not-break list reviewed: `YES`

## 2) Open Issues

| ID | Area | Severity | Description | Owner | ETA |
|---|---|---|---|---|---|
| W1-01 | Auth | Medium | `/auth/logout` requires auth now, but token-family invalidation (refresh revoke/rotation) is not implemented yet | Backend | Week 2 |
| W1-02 | Tenant Isolation / Reports | Medium | Reports rely on tenant-scoped DB dependency; explicit tenant scoping strategy for PostgreSQL shared model still open | Backend | Week 3/4 |
| W1-03 | QA Coverage | Medium | Core UI checklist remains partially unexecuted (dashboard/manual issuance/reports visual checks) | QA/Product | Week 2 |
| W1-04 | Ops (Windows local) | Low | Unicode console encoding may fail without UTF-8 env during startup/logging | DevOps | Week 2 |

## 3) Risk Assessment

- High risks:
  - No high-severity blocker observed in Day 5 tenant pre-check (11/11 pass).
- Medium risks:
  - Refresh-token/session revocation not implemented.
  - Reports tenant explicit scoping not codified for future shared-DB migration path.
  - Incomplete manual UI regression execution.
- Low risks:
  - Windows console encoding edge-case (mitigated by `PYTHONIOENCODING=utf-8`).
- Tenant pre-check reference: `docs/release/tenant-risk-log.md` (Day 5)
- Env setup reference: `docs/release/env-setup.md` (Day 6)

## 4) Decision

- Proceed to Week 2: `YES`
- Conditions to proceed:
  - [x] All critical auth checks pass (API-level quick checks)
  - [ ] No critical UI regressions (pending full manual UI run)
  - [x] No known tenant-isolation breach (Day 5 pre-check passed)

Approvals:

- Product: pending
- Tech Lead: pending
- QA: pending

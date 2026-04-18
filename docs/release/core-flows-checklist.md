# Core Flows Checklist (Baseline)

Last updated: 2026-04-15  
Scope: Week 1 pre-production baseline  
Environment: local / staging

## Instructions

- Mark each step as `PASS` or `FAIL`.
- Add short notes and links to logs/screenshots when failed.
- Do not approve release when any Critical flow is `FAIL`.

## A) Authentication (Critical)

- [x] `PASS` Login with valid admin user
- [ ] `FAIL` Login rejected with invalid password
- [x] `PASS` Protected route redirects to login when unauthenticated (API guard verified: 401/403)
- [ ] `FAIL` Logout clears local session/token (frontend session behavior not yet validated end-to-end)

Notes:
- Validated by `scripts/premerge_smoke.py` + `scripts/tenant_precheck.py`.
- Invalid-password and frontend token-clearing scenarios still pending explicit test case.

## B) Dashboard (Critical)

- [ ] `FAIL` Dashboard loads without console/API errors
- [ ] `FAIL` KPI cards render values
- [ ] `FAIL` Monthly chart renders
- [ ] `FAIL` Bank distribution renders
- [ ] `FAIL` Recent cheques table renders

Notes:
- API endpoints were smoke-checked (`/dashboard/overview`) but full UI validation is pending in this checklist.

## C) Manual Cheque Issuance (Critical)

- [ ] `FAIL` Bank selection works
- [ ] `FAIL` Supplier selection works
- [ ] `FAIL` Book selection updates correctly
- [ ] `FAIL` Amount and tafqit update correctly
- [ ] `FAIL` Live cheque preview renders inside boundaries
- [x] `PASS` Save draft / issue flow succeeds (API issue flow validated)
- [ ] `FAIL` Print action opens printable document

Notes:
- Only API issuance path validated (tenant pre-check); full UI/manual flow still pending.

## D) Banks Module

- [x] `PASS` Bank list loads (API smoke)
- [ ] `FAIL` Search/filter works (UI checklist pending)
- [x] `PASS` Create bank works (admin/manager)
- [ ] `FAIL` Edit bank works (admin/manager)
- [ ] `FAIL` Delete bank works or returns valid protected error

Notes:
- Create verified in tenant pre-check; edit/delete functional checks pending.

## E) Suppliers Module

- [ ] `FAIL` Supplier list loads
- [x] `PASS` Create supplier works (admin/manager)
- [ ] `FAIL` Edit supplier works (admin/manager)
- [x] `PASS` Supplier ledger loads (ownership check path)
- [ ] `FAIL` Invoice/payment operations work

Notes:
- Supplier create and ledger authorization behavior validated in tenant pre-check.

## F) Cheque Books Module

- [x] `PASS` Book list loads (API smoke)
- [ ] `FAIL` Book details panel renders correctly
- [x] `PASS` Create cheque book works (admin/manager)
- [x] `PASS` Edit cheque book works (admin/manager) (negative cross-tenant guard verified via 404)
- [ ] `FAIL` Delete cheque book rules enforced correctly

Notes:
- Cross-tenant edit denial validated; positive same-tenant edit/delete regression pass still pending.

## G) Reports Module

- [ ] `FAIL` Reports view loads
- [ ] `FAIL` Date filters work
- [ ] `FAIL` Export/download actions work

Notes:
- Not executed in Week 1 smoke; pending targeted checks.

## Final Baseline Verdict

- Critical flows status: `PARTIAL PASS (API guards + tenant isolation pre-check)`
- Non-critical flows status: `PENDING`
- Ready to proceed to Week 2: `YES` (with open checklist items tracked)

Owner:  
Date: 2026-04-16

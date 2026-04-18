# Must-Not-Break List

Last updated: 2026-04-15

This list defines release blockers. Any regression here blocks deployment.

## Critical Functional Areas

1. Authentication and authorization
   - Login/logout works
   - Protected routes enforced
   - Role restrictions enforced

2. Tenant isolation (Multi-company)
   - User sees only own company data
   - No cross-company access via URL/ID tampering

3. Cheque issuance lifecycle
   - Create cheque
   - Preview renders correctly
   - Print action works
   - Status transitions remain valid

4. Financial masters
   - Banks CRUD
   - Suppliers CRUD
   - Cheque books CRUD and constraints

5. Dashboard and reports
   - Dashboard endpoints load without errors
   - Reports filters and exports work

## Non-Functional Release Blockers

- Build fails (`npm run build` or backend startup errors)
- Production env vars missing
- Migration failure or data loss risk
- SSL/reverse-proxy misconfiguration
- Backup/restore unverified

## Sign-Off Requirement

Release cannot proceed unless all above are green in:

- `docs/release/core-flows-checklist.md`
- smoke tests
- staging sanity checks

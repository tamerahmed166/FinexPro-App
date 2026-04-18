# Tenant Risk Log (Day 5)

Last updated: 2026-04-16  
Scope: Pre-production multi-company isolation pre-check

## Validation Method

- Script: `scripts/tenant_precheck.py`
- Environment:
  - API base: `http://127.0.0.1:8000`
  - Seed tenant admin: `admin`
- Execution command (Windows-safe UTF-8):

```powershell
$env:PYTHONIOENCODING='utf-8'; python scripts/tenant_precheck.py
```

## Day 5 Result

- Overall result: **PASS**
- Checks passed: **11 / 11**

### Passed checks

1. Tenant A seed admin login
2. Tenant B registration
3. Tenant B admin login
4. Tenant A can create bank
5. Tenant A can create supplier
6. Tenant A can create cheque-book
7. Tenant A can create cheque
8. Tenant B cannot update Tenant A bank (`404`)
9. Tenant B cannot read Tenant A supplier ledger (`404`)
10. Tenant B cannot update Tenant A cheque-book (`404`)
11. Tenant B cannot read Tenant A cheque PDF (`404`)

## Risks Observed

### High

- None observed in this pre-check run.

### Medium

- Reports module still relies on tenant-scoped DB dependency for isolation (no explicit `company_id` filter in each report query).  
  Recommendation: enforce explicit tenant scoping or codify shared-DB tenant strategy before PostgreSQL migration.

### Low

- Windows console encoding can fail when backend prints Unicode symbols (startup logs).  
  Mitigation used for checks: `PYTHONIOENCODING=utf-8`.

## Next Actions (Week 1 continuation)

1. Keep `tenant_precheck.py` as a pre-release gate in staging.
2. Add a CI-friendly variant against ephemeral test data.
3. Expand checks to include:
   - reports endpoints cross-tenant denial
   - dashboard endpoints cross-tenant data integrity
   - users endpoint tenant-boundary edge cases

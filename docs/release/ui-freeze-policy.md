# UI Freeze Policy (Pre-Production)

Last updated: 2026-04-15

## Purpose

Protect the current approved UI/UX while hardening backend, auth, infra, and security for production.

## Freeze Rules

- No layout redesigns in existing views.
- No color palette changes for approved screens.
- No interaction-flow changes in core modules:
  - Login
  - Dashboard
  - Manual cheque issuance
  - Banks
  - Suppliers
  - Cheque books
  - Reports
- No renaming of approved navigation labels unless required for bug fix.
- No component-wide visual refactors during production hardening sprints.

## Allowed Changes During Freeze

- Bug fixes that keep behavior and visuals equivalent.
- Accessibility fixes (contrast, labels, keyboard support).
- Performance optimizations that do not alter UI structure.
- Security and auth updates.
- Backend/API/infra changes without front-end visual impact.

## Exception Process

- Any UI change requires:
  1) Reason and impact note
  2) Before/after screenshot
  3) Product approval before merge

## Enforcement

- PR must include checkbox: `I confirm no unintended UI/UX changes`.
- Release owner can reject PR if freeze policy is violated.

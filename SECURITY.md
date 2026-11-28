# Security Policy — Hyperlocal ETA Guard

## Architecture Trust Boundaries
- **Isolated Funnel & ETA SQL:** Cohort conversion and ETA variance CTEs execute in per-request SQLite instances.
- **RBAC:** `/monitor` requires `X-Role` in `{product_analyst, ops_lead, admin}` (`HTTP 403` otherwise).

## Disclosure
Report issues to `rakshaysingh5@gmail.com` or GitHub Private Vulnerability Reporting on `Rakshay94/hyperlocal-eta-guard`.

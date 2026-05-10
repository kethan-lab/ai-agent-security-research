# IAM access governance (SQLite + Python)

Minimal **identity and access management** demo: **RBAC**, engagement-scoped roles, **SoD** rules, MFA/clearance/employment checks, and automated hygiene scans. Outputs a markdown **access review** report with **NIST SP 800-53** control references.

**Stack:** Python 3.11+, SQLite (stdlib only).

## Concepts (what this directory is modeling)

This is **not** a production IdP (no Azure AD/Okta login). It is a **cybersecurity IAM/IGA lab**:

- **Identities** — Users with attributes: employment status (e.g. terminated = deny all), MFA flag, clearance vs resource **sensitivity**.
- **RBAC** — Permissions on resources are granted **via roles**; assignments can be scoped (e.g. per workload / “engagement” code).
- **Policy decisions** — For a request (user, resource, action), the engine returns **allow/deny** and a **written rationale**; outcomes can be stored in **`access_decisions`** for audit/SIEM-style review.
- **SoD (separation of duties)** — Rules forbid **toxic role pairs** (same person holding both), either globally or within one scope.
- **Hygiene / JML** — Checks flag issues such as **terminated users with remaining role assignments**, MFA gaps on **confidential** paths, wildcard permissions, **orphan roles**.
- **NIST SP 800-53** — Findings cite control families (e.g. AC, IA) so the output reads like **control-gap** language used in security assessments.

Synthetic data only; safe to run locally with `--init`.

## Files

| File | Purpose |
|------|---------|
| `schema.sql` | Users, roles, permissions, resources, SoD rules, access-decision audit table |
| `seed_data.sql` | Synthetic org + intentional control gaps |
| `database.py` | Load schema/seed |
| `policy_engine.py` | Authorisation decisions with explicit deny/allow rationale |
| `governance_checks.py` | SoD, MFA vs confidential access, JML, wildcards, orphan roles |
| `reporting.py` | Markdown report |
| `__main__.py` | CLI |

## Run

From repository root:

```bash
python3 -m project4_iam_access_governance --init --report
```

Flags: `--json-findings`, `--write-report path.md`

Synthetic data only (`example.org`).

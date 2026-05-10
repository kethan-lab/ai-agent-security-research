# IAM access governance (SQLite + Python)

Minimal **identity and access management** demo: **RBAC**, engagement-scoped roles, **SoD** rules, MFA/clearance/employment checks, and automated hygiene scans. Outputs a markdown **access review** report with **NIST SP 800-53** control references.

**Stack:** Python 3.11+, SQLite (stdlib only).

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

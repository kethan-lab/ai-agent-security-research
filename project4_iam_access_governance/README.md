# Project 4: IAM access governance lab (advisory / co-op style)

Portable **Identity & Access Management** portfolio piece aimed at **consulting co-ops** that touch IAM/IGA: role design, authorisation decisions, separation of duties, MFA posture, and joiner–mover–leaver hygiene. Built with **Python** and **SQLite** to align with the **Python | SQL | NIST frameworks** line on your resume and to extend your **SOC / network security labs** into application-layer access control and auditability.

## What employers see

| Deliverable | Why it matters for PwC-style IAM work |
|-------------|--------------------------------------|
| `schema.sql` | Logical data model for identities, roles, resources, permissions, SoD rules, and **access decision** audit entries |
| `seed_data.sql` | Fictional **ACME-2026** engagement with scoped roles and intentional control gaps |
| `policy_engine.py` | RBAC + attribute checks (clearance, MFA, employment status) with explicit allow/deny **rationale** |
| `governance_checks.py` | Automated **SoD**, MFA/confidential, terminated-account, wildcard, and orphan-role checks |
| `reporting.py` | One-command **markdown** narrative suitable as a sample working-paper style appendix |

Findings map to **NIST SP 800-53** families (e.g. **AC-2**, **AC-5**, **AC-6**, **IA-2**, **AU-*** concepts via the decision log) so you can speak the same language as GRC and IAM engineering stakeholders.

## Run

From the **repository root** (`resume example/`):

```bash
python3 -m project4_iam_access_governance --init --report
```

Other flags:

- `--json-findings` — machine-readable findings (one JSON object per line)
- `--write-report path/to/report.md` — save the markdown file

## Suggested resume bullets (tailor numbers / client language)

- *Modeled identity lifecycle and RBAC for a fictional advisory engagement in SQLite; implemented a Python policy engine with MFA, clearance, and employment-status checks and documented gaps mapped to NIST SP 800-53.*
- *Automated separation-of-duties and joiner–mover–leaver hygiene checks; generated audit-friendly access decision traces for governance review.*

## Fictional data disclaimer

All names, engagements, and assignments are **synthetic** for portfolio demonstration only.

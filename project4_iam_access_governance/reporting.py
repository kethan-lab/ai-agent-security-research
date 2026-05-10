"""Generate consulting-style narrative + structured findings list."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .governance_checks import run_governance_checks
from .policy_engine import authorize, record_decision


def build_engagement_report(conn: sqlite3.Connection) -> str:
    findings = run_governance_checks(conn)
    lines = [
        "# IAM access governance — advisory engagement report (sample artefact)",
        "",
        "_Fictional engagement (`ACME-2026`) for portfolio use. Aligned with common "
        "Identity Governance & Administration (IGA) review deliverables: policy model, "
        "authorisation decisions, and control gaps mapped to **NIST SP 800-53** families "
        "(AC, IA, AU)._",
        "",
        "## 1. Executive summary",
        "",
        "This lab simulates how an advisory team inventories **digital identities**, "
        "validates **role-based access** against resource sensitivity, and runs "
        "**hygiene checks** (SoD, MFA posture, joiner/mover/leaver). ",
        "The data layer is **SQLite** so recruiters and technical reviewers can inspect "
        "SQL, run the checks locally, and trace each recommendation to a control family.",
        "",
        "## 2. Sample authorization matrix (policy engine)",
        "",
        "Decisions below use RBAC grants scoped by **engagement** where applicable, "
        "plus attribute checks (clearance, MFA, employment status).",
        "",
        "| User | Resource | Action | Decision | Rationale |",
        "|------|----------|--------|----------|-----------|",
    ]

    scenarios = [
        (1, "engagement_share", "read", "ACME-2026"),
        (1, "client_pii_store", "read", "ACME-2026"),
        (2, "client_pii_store", "export", "ACME-2026"),
        (3, "iam_admin_console", "configure", ""),
        (4, "engagement_share", "read", "ACME-2026"),
    ]

    for uid, res, act, eng in scenarios:
        r = authorize(conn, user_id=uid, resource_name=res, action=act)
        record_decision(conn, user_id=uid, resource_name=res, action=act, result=r, engagement_code=eng)
        lines.append(
            f"| `{uid}` | `{res}` | `{act}` | **{'ALLOW' if r.allowed else 'DENY'}** | {r.reason} |"
        )

    lines.extend(
        [
            "",
            "## 3. Governance findings",
            "",
            "_Severity reflects demo prioritisation, not a live client risk register._",
            "",
        ]
    )

    if not findings:
        lines.append("_No automated findings on current snapshot._")
    else:
        sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        findings_sorted = sorted(findings, key=lambda f: sev_order.get(f.severity, 9))
        for f in findings_sorted:
            nist = ", ".join(f.nist_800_53_refs)
            lines.extend(
                [
                    f"### `{f.severity.upper()}` — {f.code}: {f.title}",
                    "",
                    f.detail,
                    "",
                    f"**NIST SP 800-53:** {nist}",
                    "",
                ]
            )

    lines.extend(
        [
            "## 4. How this maps to your resume narrative",
            "",
            "- **Network & Host Security Lab / SOC lab:** extends **least-privilege** "
            "and **detection** themes from network controls into **authorisation logic** "
            "and **audit trails** suitable for SIEM export (`audit_log_export` resource).",
            "- **Python + SQL (splinter skills):** identity data is queried with standard "
            "SQL; the policy engine is readable Python for peer review.",
            "- **Framework literacy:** findings reference NIST control families employers "
            "expect in IAM / GRC conversations (AC, IA, AU).",
            "",
            "## 5. Reproduce",
            "",
            "```bash",
            "python3 -m project4_iam_access_governance --report",
            "```",
            "",
        ]
    )

    return "\n".join(lines)


def write_sample_report(output_path: Path, conn: sqlite3.Connection) -> None:
    output_path.write_text(build_engagement_report(conn), encoding="utf-8")

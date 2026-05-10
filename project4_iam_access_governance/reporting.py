"""Markdown access review report from policy decisions + governance checks."""

from __future__ import annotations

import sqlite3

from .governance_checks import run_governance_checks
from .policy_engine import authorize, record_decision


def build_engagement_report(conn: sqlite3.Connection) -> str:
    findings = run_governance_checks(conn)
    lines = [
        "# IAM access governance — review report",
        "",
        "_Synthetic dataset (`ACME-2026`). Control references: **NIST SP 800-53** (AC, IA, AU)._",
        "",
        "## 1. Scope",
        "",
        "Snapshot covers **digital identities**, **role-based access** against resource "
        "sensitivity, and **hygiene checks**: separation of duties, MFA posture, "
        "joiner/mover/leaver, orphan roles. Policy decisions are stored in `access_decisions`.",
        "",
        "## 2. Authorisation matrix (sample requests)",
        "",
        "RBAC with engagement scope where applicable; attributes: clearance, MFA, employment status.",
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
            "## 3. Automated governance findings",
            "",
            "_Severity labels are for this demo dataset only._",
            "",
        ]
    )

    if not findings:
        lines.append("_No findings on this snapshot._")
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
            "## 4. Reproduce",
            "",
            "```bash",
            "python3 -m project4_iam_access_governance --init --report",
            "```",
            "",
        ]
    )

    return "\n".join(lines)

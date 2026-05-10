"""Governance and hygiene checks: SoD, MFA gaps, wildcards, terminated users, role accumulation."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    severity: str  # critical | high | medium | low | info
    code: str
    title: str
    detail: str
    nist_800_53_refs: tuple[str, ...]


def run_governance_checks(
    conn: sqlite3.Connection,
    *,
    max_roles_warn: int = 4,
) -> list[Finding]:
    findings: list[Finding] = []

    cur = conn.execute(
        """
        SELECT u.id, u.email, u.employment_status,
               COUNT(*) AS role_cnt
        FROM users u
        JOIN user_roles ur ON ur.user_id = u.id
        WHERE u.employment_status = 'terminated'
        GROUP BY u.id
        """
    )
    for row in cur:
        findings.append(
            Finding(
                "critical",
                "IGA-TERM-001",
                "Terminated user retains role assignments",
                f"User {row['email']} (id={row['id']}) is terminated but has "
                f"{row['role_cnt']} assignment(s); remove per joiner-mover-leaver controls.",
                ("AC-2", "AC-2(3)"),
            )
        )

    cur = conn.execute(
        """
        SELECT DISTINCT u.id, u.email
        FROM users u
        JOIN user_roles ur ON ur.user_id = u.id
        JOIN role_permissions rp ON rp.role_id = ur.role_id
        JOIN permissions p ON p.id = rp.permission_id
        JOIN resources res ON res.id = p.resource_id
        WHERE u.mfa_enrolled = 0 AND res.sensitivity = 'confidential'
        """
    )
    for row in cur:
        findings.append(
            Finding(
                "high",
                "AC-MFA-001",
                "User without MFA mapped to confidential resource access",
                f"{row['email']}: align with conditional access / phishing-resistant MFA for privileged paths.",
                ("IA-2", "AC-17"),
            )
        )

    cur = conn.execute(
        "SELECT id, role_a_id, role_b_id, engagement_scoped, description FROM sod_rules"
    )
    for rule in cur.fetchall():
        ra, rb = rule["role_a_id"], rule["role_b_id"]
        if rule["engagement_scoped"]:
            cur2 = conn.execute(
                """
                SELECT DISTINCT a.user_id, u.email, a.engagement_code AS eng
                FROM user_roles a
                JOIN user_roles b
                  ON a.user_id = b.user_id
                 AND a.engagement_code = b.engagement_code
                 AND a.engagement_code != ''
                JOIN users u ON u.id = a.user_id
                WHERE a.role_id != b.role_id
                  AND (
                      (a.role_id = ? AND b.role_id = ?)
                   OR (a.role_id = ? AND b.role_id = ?)
                  )
                """,
                (ra, rb, rb, ra),
            )
        else:
            cur2 = conn.execute(
                """
                SELECT DISTINCT ur1.user_id, u.email, '' AS eng
                FROM user_roles ur1
                JOIN user_roles ur2 ON ur1.user_id = ur2.user_id
                JOIN users u ON u.id = ur1.user_id
                WHERE ur1.role_id != ur2.role_id
                  AND (
                      (ur1.role_id = ? AND ur2.role_id = ?)
                   OR (ur1.role_id = ? AND ur2.role_id = ?)
                  )
                """,
                (ra, rb, rb, ra),
            )
        for row in cur2:
            findings.append(
                Finding(
                    "high",
                    "AC-SOD-001",
                    "Separation-of-duties conflict",
                    f"{row['email']} (user {row['user_id']}): {rule['description']} "
                    f"[engagement={row['eng'] or 'global'}]",
                    ("AC-5", "SI-12"),
                )
            )

    cur = conn.execute(
        """
        SELECT u.email, COUNT(DISTINCT ur.role_id) AS n
        FROM users u
        JOIN user_roles ur ON ur.user_id = u.id
        WHERE u.employment_status = 'active'
        GROUP BY u.id
        HAVING n > ?
        """,
        (max_roles_warn,),
    )
    for row in cur:
        findings.append(
            Finding(
                "medium",
                "AC-LEAST-001",
                "High role accumulation for active user",
                f"{row['email']}: {row['n']} distinct roles — review for scope creep and periodic certification.",
                ("AC-6", "AC-6(7)"),
            )
        )

    cur = conn.execute(
        """
        SELECT DISTINCT r.name, p.action, res.name AS res_name
        FROM permissions p
        JOIN resources res ON res.id = p.resource_id
        JOIN role_permissions rp ON rp.permission_id = p.id
        JOIN roles r ON r.id = rp.role_id
        WHERE p.action IN ('*', 'all') OR res.name = '*'
        """
    )
    for row in cur:
        findings.append(
            Finding(
                "medium",
                "AC-WILD-001",
                "Wildcard-style permission detected",
                f"Role `{row['name']}` has `{row['action']}` on `{row['res_name']}` — avoid coarse grants in production IAM.",
                ("AC-6", "AC-3"),
            )
        )

    cur = conn.execute("SELECT COUNT(*) AS c FROM roles ro WHERE NOT EXISTS (SELECT 1 FROM user_roles ur WHERE ur.role_id = ro.id)")
    orphan = cur.fetchone()["c"]
    if orphan:
        findings.append(
            Finding(
                "low",
                "IGA-HYG-001",
                "Orphan roles with zero assignments",
                f"{orphan} role(s) have no members — candidates for archival in IGA cleanup.",
                ("AC-2", "CM-2"),
            )
        )

    return findings

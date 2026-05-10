"""RBAC + attribute checks (ABAC-style) with auditable decisions."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

# Ordering matches sensitivity ladder for simple dominance checks
_SENS_ORDER = {"public": 0, "internal": 1, "confidential": 2}


@dataclass(frozen=True)
class AuthzResult:
    allowed: bool
    reason: str


def _clearance_rank(level: str) -> int:
    return _SENS_ORDER.get(level, 0)


def authorize(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    resource_name: str,
    action: str,
) -> AuthzResult:
    cur = conn.execute(
        """
        SELECT id, mfa_enrolled, employment_status, clearance_level
        FROM users WHERE id = ?
        """,
        (user_id,),
    )
    row = cur.fetchone()
    if row is None:
        return AuthzResult(False, "User not found")
    if row["employment_status"] == "terminated":
        return AuthzResult(False, "Account terminated; all access denied")
    if row["employment_status"] != "active":
        return AuthzResult(False, f"Non-active employment status: {row['employment_status']}")

    cur = conn.execute(
        """
        SELECT r.id, r.sensitivity, r.engagement_code AS res_eng
        FROM resources r WHERE r.name = ?
        """,
        (resource_name,),
    )
    res = cur.fetchone()
    if res is None:
        return AuthzResult(False, "Unknown resource")

    if res["sensitivity"] == "confidential" and not row["mfa_enrolled"]:
        return AuthzResult(
            False,
            "MFA required for confidential resources (policy: step-up / conditional access pattern)",
        )

    if _clearance_rank(row["clearance_level"]) < _clearance_rank(res["sensitivity"]):
        return AuthzResult(
            False,
            f"Insufficient clearance: user={row['clearance_level']} resource={res['sensitivity']}",
        )

    res_eng = res["res_eng"] or ""
    cur = conn.execute(
        """
        SELECT DISTINCT p.action
        FROM user_roles ur
        JOIN role_permissions rp ON rp.role_id = ur.role_id
        JOIN permissions p ON p.id = rp.permission_id
        JOIN resources res ON res.id = p.resource_id
        WHERE ur.user_id = ?
          AND res.name = ?
          AND p.action = ?
          AND (
                ur.engagement_code = ''
             OR res.engagement_code = ''
             OR ur.engagement_code = res.engagement_code
          )
        """,
        (user_id, resource_name, action),
    )
    if cur.fetchone() is None:
        return AuthzResult(False, "No matching role permission for resource/action (RBAC deny)")

    return AuthzResult(True, "RBAC allow + attribute checks satisfied")


def record_decision(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    resource_name: str,
    action: str,
    result: AuthzResult,
    engagement_code: str = "",
) -> None:
    conn.execute(
        """
        INSERT INTO access_decisions
          (user_id, resource_name, action, allowed, reason, engagement_code)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            resource_name,
            action,
            1 if result.allowed else 0,
            result.reason,
            engagement_code or "",
        ),
    )
    conn.commit()

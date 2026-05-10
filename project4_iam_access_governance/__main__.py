"""CLI: reset demo DB, run governance checks, emit markdown report."""

from __future__ import annotations

import argparse
from pathlib import Path

from .database import connect, reset_db
from .governance_checks import run_governance_checks
from .reporting import build_engagement_report


def _repo_root() -> Path:
    return Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(
        description="IAM access governance lab — SQLite RBAC, SoD, MFA, audit trail.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=_repo_root() / "iam_governance_lab.db",
        help="SQLite database path (recreated with --init).",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Drop DB and reload schema + seed data.",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Print markdown engagement report to stdout.",
    )
    parser.add_argument(
        "--write-report",
        type=Path,
        help="Write markdown report to this path (implies --report generation).",
    )
    parser.add_argument(
        "--json-findings",
        action="store_true",
        help="Print findings as JSON lines to stdout.",
    )
    args = parser.parse_args()

    root = _repo_root()
    schema = root / "schema.sql"
    seed = root / "seed_data.sql"

    if args.init or not args.db.exists():
        conn = reset_db(args.db, schema, seed)
    else:
        conn = connect(args.db)

    try:
        if args.json_findings:
            import json

            for f in run_governance_checks(conn):
                print(
                    json.dumps(
                        {
                            "severity": f.severity,
                            "code": f.code,
                            "title": f.title,
                            "detail": f.detail,
                            "nist_800_53_refs": list(f.nist_800_53_refs),
                        }
                    )
                )

        if args.report or args.write_report:
            text = build_engagement_report(conn)
            if args.write_report:
                args.write_report.parent.mkdir(parents=True, exist_ok=True)
                args.write_report.write_text(text, encoding="utf-8")
                print(f"Wrote {args.write_report}")
            else:
                print(text)

        if not (args.report or args.write_report or args.json_findings):
            n = len(run_governance_checks(conn))
            print(f"Open project4_iam_access_governance/README.md. DB ready at {args.db}.")
            print(f"Governance findings on seed data: {n} (run with --report).")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

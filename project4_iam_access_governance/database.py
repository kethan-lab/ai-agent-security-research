"""SQLite persistence for the IAM governance lab (no third-party deps)."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection, schema_path: Path, seed_path: Path | None = None) -> None:
    schema_sql = schema_path.read_text()
    conn.executescript(schema_sql)
    if seed_path and seed_path.is_file():
        conn.executescript(seed_path.read_text())
    conn.commit()


def reset_db(db_path: Path, schema_path: Path, seed_path: Path | None = None) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = connect(db_path)
    init_db(conn, schema_path, seed_path)
    return conn

-- Advisory IAM lab schema: identity lifecycle, RBAC, separation of duties, audit.
-- Portable SQLite; maps conceptually to enterprise IdP + IGA patterns.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           TEXT NOT NULL UNIQUE,
    display_name    TEXT NOT NULL,
    department      TEXT NOT NULL,
    mfa_enrolled    INTEGER NOT NULL DEFAULT 0 CHECK (mfa_enrolled IN (0, 1)),
    employment_status TEXT NOT NULL DEFAULT 'active'
        CHECK (employment_status IN ('active', 'leave', 'terminated')),
    clearance_level TEXT NOT NULL DEFAULT 'internal'
        CHECK (clearance_level IN ('public', 'internal', 'confidential')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS resources (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL UNIQUE,
    description  TEXT,
    sensitivity  TEXT NOT NULL DEFAULT 'internal'
        CHECK (sensitivity IN ('public', 'internal', 'confidential')),
    engagement_code TEXT
);

CREATE TABLE IF NOT EXISTS permissions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL,
    action      TEXT NOT NULL,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE,
    UNIQUE (resource_id, action)
);

CREATE TABLE IF NOT EXISTS roles (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id       INTEGER NOT NULL,
    permission_id INTEGER NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id         INTEGER NOT NULL,
    role_id         INTEGER NOT NULL,
    engagement_code TEXT NOT NULL DEFAULT '',
    assigned_at     TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, role_id, engagement_code),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
);

-- Mutual exclusion: a user must not hold both roles on the same engagement (SoD).
CREATE TABLE IF NOT EXISTS sod_rules (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    role_a_id       INTEGER NOT NULL,
    role_b_id       INTEGER NOT NULL,
    engagement_scoped INTEGER NOT NULL DEFAULT 1 CHECK (engagement_scoped IN (0, 1)),
    description     TEXT NOT NULL,
    FOREIGN KEY (role_a_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (role_b_id) REFERENCES roles(id) ON DELETE CASCADE,
    UNIQUE (role_a_id, role_b_id)
);

CREATE TABLE IF NOT EXISTS access_decisions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    decided_at   TEXT NOT NULL DEFAULT (datetime('now')),
    user_id      INTEGER NOT NULL,
    resource_name TEXT NOT NULL,
    action       TEXT NOT NULL,
    allowed      INTEGER NOT NULL CHECK (allowed IN (0, 1)),
    reason       TEXT NOT NULL,
    engagement_code TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_access_decisions_user ON access_decisions(user_id);
CREATE INDEX IF NOT EXISTS idx_access_decisions_time ON access_decisions(decided_at);

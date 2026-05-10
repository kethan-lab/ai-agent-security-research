-- Sample advisory engagement: IAM hardening & access governance assessment (fictional client).

INSERT INTO resources (name, description, sensitivity, engagement_code) VALUES
  ('engagement_share', 'Shared engagement workspace (SOW, status reports)', 'internal', 'ACME-2026'),
  ('client_pii_store', 'Restricted client identity data export', 'confidential', 'ACME-2026'),
  ('iam_admin_console', 'Simulated IdP / IGA admin functions', 'confidential', ''),
  ('audit_log_export', 'SIEM-ready access review export', 'internal', '');

INSERT INTO permissions (resource_id, action) VALUES
  (1, 'read'),
  (1, 'write'),
  (2, 'read'),
  (2, 'export'),
  (3, 'read'),
  (3, 'configure'),
  (4, 'read'),
  (4, 'export');

INSERT INTO roles (name, description) VALUES
  ('coop_analyst', 'Co-op: data gathering, read-only engagement artifacts'),
  ('consultant', 'Delivery: read/write engagement workspace'),
  ('iam_engineer', 'Design & implement IAM patterns, configure integrations'),
  ('access_reviewer', 'Certification / governance: read audit & exports'),
  ('privileged_operator', 'Break-glass style admin on IAM console (use sparingly)'),
  ('stale_engagement_role', 'Remnant role from closed workstream — candidate for IGA archival');

-- role_permissions: role_id matches insert order starting at 1
INSERT INTO role_permissions (role_id, permission_id) VALUES
  (1, 1),
  (2, 1), (2, 2),
  (3, 1), (3, 2), (3, 3), (3, 4), (3, 6), (3, 7),
  (4, 7), (4, 8),
  (5, 6), (5, 7);

INSERT INTO users (email, display_name, department, mfa_enrolled, employment_status, clearance_level) VALUES
  ('you@advisory.example', 'Portfolio User (Co-op profile)', 'Cyber Advisory', 1, 'active', 'internal'),
  ('peer@advisory.example', 'Peer Consultant', 'Cyber Advisory', 1, 'active', 'confidential'),
  ('risk@advisory.example', 'Risk Analyst', 'Risk', 0, 'active', 'internal'),
  ('alum@advisory.example', 'Former Contractor', 'Cyber Advisory', 1, 'terminated', 'internal');

INSERT INTO user_roles (user_id, role_id, engagement_code) VALUES
  (1, 1, 'ACME-2026'),
  (2, 2, 'ACME-2026'),
  (2, 3, 'ACME-2026'),
  (2, 4, ''),
  (3, 3, 'ACME-2026'),
  (3, 5, ''),
  (4, 1, 'ACME-2026');

-- iam_engineer + privileged_operator on same person would be toxic; SoD catches combinations.
INSERT INTO sod_rules (role_a_id, role_b_id, engagement_scoped, description) VALUES
  (3, 5, 0, 'IAM engineer must not also hold privileged operator (admin / break-glass separation)'),
  (2, 3, 1, 'Same engagement: consultant delivery vs IAM engineer separation where both change access');

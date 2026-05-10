-- Synthetic tenant: IAM assessment exercise (no real org or people).

INSERT INTO resources (name, description, sensitivity, engagement_code) VALUES
  ('engagement_share', 'Shared workspace (SOW, status reports)', 'internal', 'ACME-2026'),
  ('client_pii_store', 'Restricted identity data export', 'confidential', 'ACME-2026'),
  ('iam_admin_console', 'Simulated IdP / IGA admin', 'confidential', ''),
  ('audit_log_export', 'Access review export for SIEM/analysis', 'internal', '');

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
  ('analyst_readonly', 'Read-only on engagement workspace'),
  ('consultant', 'Read/write engagement workspace'),
  ('iam_engineer', 'IAM design and integration'),
  ('access_reviewer', 'Read/audit exports'),
  ('privileged_operator', 'Break-glass IAM console operator'),
  ('stale_engagement_role', 'Unused role — candidate for archival');

INSERT INTO role_permissions (role_id, permission_id) VALUES
  (1, 1),
  (2, 1), (2, 2),
  (3, 1), (3, 2), (3, 3), (3, 4), (3, 6), (3, 7),
  (4, 7), (4, 8),
  (5, 6), (5, 7);

INSERT INTO users (email, display_name, department, mfa_enrolled, employment_status, clearance_level) VALUES
  ('user1@example.org', 'Sample Analyst', 'Security', 1, 'active', 'internal'),
  ('user2@example.org', 'Sample Engineer', 'Security', 1, 'active', 'confidential'),
  ('user3@example.org', 'Sample Operator', 'Risk', 0, 'active', 'internal'),
  ('user4@example.org', 'Former Contractor', 'Security', 1, 'terminated', 'internal');

INSERT INTO user_roles (user_id, role_id, engagement_code) VALUES
  (1, 1, 'ACME-2026'),
  (2, 2, 'ACME-2026'),
  (2, 3, 'ACME-2026'),
  (2, 4, ''),
  (3, 3, 'ACME-2026'),
  (3, 5, ''),
  (4, 1, 'ACME-2026');

INSERT INTO sod_rules (role_a_id, role_b_id, engagement_scoped, description) VALUES
  (3, 5, 0, 'IAM engineer must not also hold privileged operator (admin / break-glass separation)'),
  (2, 3, 1, 'Same engagement: consultant vs IAM engineer where both change access');

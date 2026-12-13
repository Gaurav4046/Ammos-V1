-- ============================================================================
-- Migration: 00024_identity_soft_delete_columns.sql
-- Description: Ensure existing PostgreSQL identity tables include ORM soft-delete columns
-- ============================================================================

BEGIN;

ALTER TABLE users ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_by UUID NULL;
CREATE INDEX IF NOT EXISTS idx_users_is_deleted ON users(is_deleted);

ALTER TABLE roles ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE roles ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL;
CREATE INDEX IF NOT EXISTS idx_roles_is_deleted ON roles(is_deleted);

ALTER TABLE api_keys ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE api_keys ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL;
CREATE INDEX IF NOT EXISTS idx_api_keys_is_deleted ON api_keys(is_deleted);

COMMIT;

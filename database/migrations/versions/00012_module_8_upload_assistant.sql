-- ============================================================================
-- Migration: 00012_module_8_upload_assistant.sql
-- Description: Module 8 — Upload Assistant Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_upload_packages table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_upload_packages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES agency_proposals(id) ON DELETE CASCADE,
    platform_name VARCHAR(100) NOT NULL,
    package_name VARCHAR(255) NOT NULL,
    file_paths JSONB NOT NULL,
    upload_instructions TEXT NOT NULL,
    captions TEXT NOT NULL,
    descriptions TEXT NOT NULL,
    tags JSONB NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'READY_FOR_OWNER_UPLOAD',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_up_prop_id ON agency_upload_packages(proposal_id);
CREATE INDEX IF NOT EXISTS idx_up_platform ON agency_upload_packages(platform_name);
CREATE INDEX IF NOT EXISTS idx_up_status ON agency_upload_packages(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_upload_packages CASCADE;
COMMIT;
*/

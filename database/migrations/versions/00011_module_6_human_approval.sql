-- ============================================================================
-- Migration: 00011_module_6_human_approval.sql
-- Description: Module 6 — Human Approval System Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_human_approvals table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_human_approvals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    approval_type VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id VARCHAR(100) NOT NULL,
    summary TEXT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING',
    telegram_message_id VARCHAR(100) NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_h_appr_type ON agency_human_approvals(approval_type);
CREATE INDEX IF NOT EXISTS idx_h_appr_entity ON agency_human_approvals(entity_id);
CREATE INDEX IF NOT EXISTS idx_h_appr_status ON agency_human_approvals(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_human_approvals CASCADE;
COMMIT;
*/

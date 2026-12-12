-- ============================================================================
-- Migration: 00013_module_9_client_communication.sql
-- Description: Module 9 — Client Communication Intelligence Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_client_communications table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_client_communications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES agency_proposals(id) ON DELETE CASCADE,
    message_type VARCHAR(100) NOT NULL,
    client_name VARCHAR(255) NOT NULL,
    message_body TEXT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING_APPROVAL',
    telegram_message_id VARCHAR(100) NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_comm_prop_id ON agency_client_communications(proposal_id);
CREATE INDEX IF NOT EXISTS idx_comm_type ON agency_client_communications(message_type);
CREATE INDEX IF NOT EXISTS idx_comm_status ON agency_client_communications(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_client_communications CASCADE;
COMMIT;
*/

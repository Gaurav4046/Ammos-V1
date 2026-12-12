-- ============================================================================
-- Migration: 00008_module_3_proposal_intelligence.sql
-- Description: Module 3 — Proposal Intelligence Engine Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_proposals table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_proposals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    opportunity_id UUID NOT NULL REFERENCES agency_opportunities(id) ON DELETE CASCADE,
    proposal_text TEXT NOT NULL,
    proposed_price DOUBLE PRECISION NOT NULL,
    proposed_timeline VARCHAR(100) NOT NULL,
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

CREATE INDEX IF NOT EXISTS idx_prop_opp_id ON agency_proposals(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_prop_status ON agency_proposals(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_proposals CASCADE;
COMMIT;
*/

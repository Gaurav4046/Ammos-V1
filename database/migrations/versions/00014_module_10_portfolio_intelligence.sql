-- ============================================================================
-- Migration: 00014_module_10_portfolio_intelligence.sql
-- Description: Module 10 — Portfolio Intelligence Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_portfolio_items table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_portfolio_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES agency_proposals(id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    case_study_payload JSONB NOT NULL,
    portfolio_entry_payload JSONB NOT NULL,
    website_update_payload JSONB NOT NULL,
    social_posts JSONB NOT NULL,
    video_script TEXT NOT NULL,
    achievement_report JSONB NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'PUBLISHED',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_port_prop_id ON agency_portfolio_items(proposal_id);
CREATE INDEX IF NOT EXISTS idx_port_status ON agency_portfolio_items(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_portfolio_items CASCADE;
COMMIT;
*/

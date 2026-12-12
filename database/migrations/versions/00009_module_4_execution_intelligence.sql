-- ============================================================================
-- Migration: 00009_module_4_execution_intelligence.sql
-- Description: Module 4 — Execution Intelligence Engine Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_deliverables table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_deliverables (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES agency_proposals(id) ON DELETE CASCADE,
    deliverable_type VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    content_payload JSONB NOT NULL,
    file_path VARCHAR(500) NULL,
    quality_score DOUBLE PRECISION NOT NULL DEFAULT 85.0,
    status VARCHAR(50) NOT NULL DEFAULT 'GENERATED',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_deliv_prop_id ON agency_deliverables(proposal_id);
CREATE INDEX IF NOT EXISTS idx_deliv_type ON agency_deliverables(deliverable_type);
CREATE INDEX IF NOT EXISTS idx_deliv_status ON agency_deliverables(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_deliverables CASCADE;
COMMIT;
*/

-- ============================================================================
-- Migration: 00015_module_11_learning_intelligence.sql
-- Description: Module 11 — Learning Intelligence Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_learning_logs table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_learning_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES agency_proposals(id) ON DELETE CASCADE,
    proposal_win_rate DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    client_rating DOUBLE PRECISION NOT NULL DEFAULT 5.0,
    delivery_quality_score DOUBLE PRECISION NOT NULL DEFAULT 88.5,
    time_taken_days INTEGER NOT NULL DEFAULT 14,
    actual_profit DOUBLE PRECISION NOT NULL DEFAULT 700.0,
    mistakes_logged JSONB NULL,
    prompt_optimizations JSONB NULL,
    workflow_optimizations JSONB NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_learn_prop_id ON agency_learning_logs(proposal_id);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_learning_logs CASCADE;
COMMIT;
*/

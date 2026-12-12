-- ============================================================================
-- Migration: 00017_capability_decision_engine.sql
-- Description: Capability Decision Engine (CDE) v1.0 Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_capability_evaluations table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_capability_evaluations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    opportunity_id UUID NOT NULL REFERENCES agency_opportunities(id) ON DELETE CASCADE,
    capability_score DOUBLE PRECISION NOT NULL,
    confidence_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    automation_level VARCHAR(50) NOT NULL,
    criteria_scores JSONB NOT NULL,
    risk_summary JSONB NOT NULL,
    required_human_actions JSONB NOT NULL,
    recommended_workflow VARCHAR(100) NOT NULL,
    estimated_cost DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    estimated_time_days INTEGER NOT NULL DEFAULT 7,
    expected_profit DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    recommendation TEXT NOT NULL,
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

CREATE INDEX IF NOT EXISTS idx_cde_opp_id ON agency_capability_evaluations(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_cde_score ON agency_capability_evaluations(capability_score);
CREATE INDEX IF NOT EXISTS idx_cde_automation ON agency_capability_evaluations(automation_level);
CREATE INDEX IF NOT EXISTS idx_cde_status ON agency_capability_evaluations(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_capability_evaluations CASCADE;
COMMIT;
*/

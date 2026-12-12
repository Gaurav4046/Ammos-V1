-- ============================================================================
-- Migration: 00016_module_12_business_growth_intelligence.sql
-- Description: Module 12 — Business Growth Intelligence Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_growth_suggestions table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_growth_suggestions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    suggestion_type VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    estimated_revenue_impact DOUBLE PRECISION NOT NULL DEFAULT 5000.0,
    implementation_difficulty VARCHAR(50) NOT NULL DEFAULT 'LOW',
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_growth_type ON agency_growth_suggestions(suggestion_type);
CREATE INDEX IF NOT EXISTS idx_growth_status ON agency_growth_suggestions(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_growth_suggestions CASCADE;
COMMIT;
*/

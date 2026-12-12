-- ============================================================================
-- Migration: 00006_module_1_opportunity_intelligence.sql
-- Description: Module 1 — Opportunity Intelligence Engine Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_opportunities table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_opportunities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_platform VARCHAR(100) NOT NULL,
    client_name VARCHAR(255) NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NULL,
    budget DOUBLE PRECISION NULL,
    deadline TIMESTAMP WITH TIME ZONE NULL,
    category VARCHAR(100) NOT NULL,
    required_skills JSONB NULL,
    country VARCHAR(100) NULL,
    language VARCHAR(50) NOT NULL DEFAULT 'English',
    difficulty VARCHAR(50) NOT NULL DEFAULT 'MEDIUM',
    estimated_profit DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    competition VARCHAR(50) NOT NULL DEFAULT 'MEDIUM',
    success_probability DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    opportunity_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    quality_status VARCHAR(50) NOT NULL DEFAULT 'HIGH_QUALITY',
    raw_data JSONB NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL,
    version INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_opp_source ON agency_opportunities(source_platform);
CREATE INDEX IF NOT EXISTS idx_opp_category ON agency_opportunities(category);
CREATE INDEX IF NOT EXISTS idx_opp_score ON agency_opportunities(opportunity_score);
CREATE INDEX IF NOT EXISTS idx_opp_status ON agency_opportunities(quality_status);
CREATE INDEX IF NOT EXISTS idx_opp_is_deleted ON agency_opportunities(is_deleted);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_opportunities CASCADE;
COMMIT;
*/

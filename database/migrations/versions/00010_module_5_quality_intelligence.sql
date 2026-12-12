-- ============================================================================
-- Migration: 00010_module_5_quality_intelligence.sql
-- Description: Module 5 — Quality Intelligence Engine Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_quality_reviews table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_quality_reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deliverable_id UUID NOT NULL REFERENCES agency_deliverables(id) ON DELETE CASCADE,
    grammar_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    design_score DOUBLE PRECISION NOT NULL DEFAULT 85.0,
    performance_score DOUBLE PRECISION NOT NULL DEFAULT 88.0,
    seo_score DOUBLE PRECISION NOT NULL DEFAULT 82.0,
    brand_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    security_score DOUBLE PRECISION NOT NULL DEFAULT 95.0,
    logic_score DOUBLE PRECISION NOT NULL DEFAULT 88.0,
    overall_quality_score DOUBLE PRECISION NOT NULL DEFAULT 88.0,
    improvements_made JSONB NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'PASSED',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_qual_deliv_id ON agency_quality_reviews(deliverable_id);
CREATE INDEX IF NOT EXISTS idx_qual_score ON agency_quality_reviews(overall_quality_score);
CREATE INDEX IF NOT EXISTS idx_qual_status ON agency_quality_reviews(status);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_quality_reviews CASCADE;
COMMIT;
*/

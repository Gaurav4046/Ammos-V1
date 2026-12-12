-- ============================================================================
-- Migration: 00007_module_2_requirement_intelligence.sql
-- Description: Module 2 — Requirement Intelligence Engine Migration
-- Schema: YDB AI Agency OS v2.0
-- Up Migration: Creates agency_requirement_analyses table
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

CREATE TABLE IF NOT EXISTS agency_requirement_analyses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    opportunity_id UUID NOT NULL UNIQUE REFERENCES agency_opportunities(id) ON DELETE CASCADE,
    executive_summary TEXT NOT NULL,
    project_scope TEXT NOT NULL,
    deliverables JSONB NOT NULL,
    required_technologies JSONB NOT NULL,
    estimated_timeline VARCHAR(100) NOT NULL,
    estimated_cost DOUBLE PRECISION NOT NULL,
    business_risks JSONB NULL,
    missing_information JSONB NULL,
    client_questions JSONB NOT NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at TIMESTAMP WITH TIME ZONE NULL,
    deleted_by UUID NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_req_opp_id ON agency_requirement_analyses(opportunity_id);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS agency_requirement_analyses CASCADE;
COMMIT;
*/

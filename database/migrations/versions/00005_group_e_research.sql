-- ============================================================================
-- Migration: 00005_group_e_research.sql
-- Description: Group E — Research Table Group Migration (5 Tables)
-- Schema: EDSS v1.0 Chapter 2
-- Up Migration: Creates research_requests, market_research, competitor_intelligence, keyword_research, opportunity_scores
-- Down Migration: Full idempotent rollback support
-- ============================================================================

-- UP MIGRATION
BEGIN;

-- Table E001: research_requests
CREATE TABLE IF NOT EXISTS research_requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    topic VARCHAR(255) NOT NULL,
    target_niche VARCHAR(150) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'SUBMITTED',
    parameters JSONB NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL,
    version INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_res_req_topic ON research_requests(topic);
CREATE INDEX IF NOT EXISTS idx_res_req_status ON research_requests(status);

-- Table E002: market_research
CREATE TABLE IF NOT EXISTS market_research (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES research_requests(id) ON DELETE CASCADE,
    market_size_estimate DOUBLE PRECISION NULL,
    demand_trend VARCHAR(100) NOT NULL DEFAULT 'STABLE',
    raw_data JSONB NULL,
    summary TEXT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_mkt_res_req ON market_research(request_id);

-- Table E003: competitor_intelligence
CREATE TABLE IF NOT EXISTS competitor_intelligence (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES research_requests(id) ON DELETE CASCADE,
    competitor_name VARCHAR(255) NOT NULL,
    price_point DOUBLE PRECISION NULL,
    strengths JSONB NULL,
    weaknesses JSONB NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_comp_intel_req ON competitor_intelligence(request_id);

-- Table E004: keyword_research
CREATE TABLE IF NOT EXISTS keyword_research (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES research_requests(id) ON DELETE CASCADE,
    keyword VARCHAR(255) NOT NULL,
    search_volume INTEGER NOT NULL DEFAULT 0,
    competition_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_kw_res_req ON keyword_research(request_id);
CREATE INDEX IF NOT EXISTS idx_kw_res_kw ON keyword_research(keyword);

-- Table E005: opportunity_scores
CREATE TABLE IF NOT EXISTS opportunity_scores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES research_requests(id) ON DELETE CASCADE,
    score DOUBLE PRECISION NOT NULL,
    confidence DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    recommendation VARCHAR(50) NOT NULL DEFAULT 'REVIEW',
    breakdown JSONB NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by UUID NULL,
    updated_by UUID NULL
);

CREATE INDEX IF NOT EXISTS idx_opp_scores_req ON opportunity_scores(request_id);
CREATE INDEX IF NOT EXISTS idx_opp_scores_val ON opportunity_scores(score);

COMMIT;

-- DOWN MIGRATION (ROLLBACK)
/*
BEGIN;
DROP TABLE IF EXISTS opportunity_scores CASCADE;
DROP TABLE IF EXISTS keyword_research CASCADE;
DROP TABLE IF EXISTS competitor_intelligence CASCADE;
DROP TABLE IF EXISTS market_research CASCADE;
DROP TABLE IF EXISTS research_requests CASCADE;
COMMIT;
*/

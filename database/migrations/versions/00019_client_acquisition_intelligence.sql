-- Database Migration 00019: Client Acquisition Intelligence & Business Capability 01
-- System: AMMOS AI Revenue Operating System
-- Version: 2.0-revenue-os

-- Market Intelligence Reports Table
CREATE TABLE IF NOT EXISTS market_intelligence_reports (
    id VARCHAR(64) PRIMARY KEY,
    category VARCHAR(128) NOT NULL,
    demand_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    rate_benchmark_hourly DOUBLE PRECISION NOT NULL DEFAULT 75.0,
    rate_benchmark_fixed DOUBLE PRECISION NOT NULL DEFAULT 3500.0,
    remote_hiring_trend VARCHAR(64) DEFAULT 'STABLE',
    top_countries_json TEXT,
    seasonality_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Client Psychology Profiles Table
CREATE TABLE IF NOT EXISTS client_psychology_profiles (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64) NOT NULL,
    persona_type VARCHAR(64) NOT NULL DEFAULT 'STARTUP_FOUNDER',
    communication_style VARCHAR(64) NOT NULL DEFAULT 'DIRECT_ROI',
    trust_strategy VARCHAR(128) NOT NULL,
    pricing_sensitivity VARCHAR(32) NOT NULL DEFAULT 'MODERATE',
    decision_style VARCHAR(64) NOT NULL DEFAULT 'ANALYTICAL',
    risk_tolerance DOUBLE PRECISION NOT NULL DEFAULT 0.5,
    urgency_level VARCHAR(32) NOT NULL DEFAULT 'MEDIUM',
    recommendations_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Opportunity Intelligence 2.0 Scores Table
CREATE TABLE IF NOT EXISTS opportunity_scores_v2 (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64) NOT NULL,
    win_probability DOUBLE PRECISION NOT NULL DEFAULT 0.5,
    profit_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.2,
    competition_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    urgency_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    relationship_value DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    portfolio_value DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    learning_value DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    future_revenue DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    maintenance_potential DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    upsell_potential DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    referral_potential DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    strategic_importance DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    final_priority_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    score_explanations_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Competitor Pricing Analysis Table
CREATE TABLE IF NOT EXISTS competitor_pricing_analyses (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64) NOT NULL,
    market_average_price DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    competitor_min_price DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    competitor_max_price DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    recommended_bid DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    min_profitable_bid DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    max_acceptable_bid DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    pricing_confidence DOUBLE PRECISION NOT NULL DEFAULT 0.8,
    rationale TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Outreach Strategies Table
CREATE TABLE IF NOT EXISTS outreach_strategies (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64),
    opportunity_id VARCHAR(64),
    channel VARCHAR(32) NOT NULL DEFAULT 'EMAIL',
    subject VARCHAR(255),
    message_body TEXT NOT NULL,
    rationale TEXT NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'GENERATED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Win Probability AI Predictions Table
CREATE TABLE IF NOT EXISTS win_predictions (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64) NOT NULL,
    win_chance DOUBLE PRECISION NOT NULL DEFAULT 0.5,
    negotiation_chance DOUBLE PRECISION NOT NULL DEFAULT 0.3,
    rejection_chance DOUBLE PRECISION NOT NULL DEFAULT 0.2,
    ghosting_chance DOUBLE PRECISION NOT NULL DEFAULT 0.1,
    upsell_chance DOUBLE PRECISION NOT NULL DEFAULT 0.4,
    maintenance_chance DOUBLE PRECISION NOT NULL DEFAULT 0.5,
    rationale TEXT NOT NULL,
    suggestions_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Acquisition Learning Loop Logs Table
CREATE TABLE IF NOT EXISTS acquisition_learning_logs (
    id VARCHAR(64) PRIMARY KEY,
    deal_id VARCHAR(64) NOT NULL,
    client_id VARCHAR(64),
    outcome VARCHAR(32) NOT NULL,
    original_pricing DOUBLE PRECISION NOT NULL,
    actual_pricing DOUBLE PRECISION NOT NULL,
    lessons_learned_json TEXT,
    strategic_recommendations_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indices for performance
CREATE INDEX IF NOT EXISTS idx_opportunity_scores_v2_opp ON opportunity_scores_v2(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_opportunity_scores_v2_priority ON opportunity_scores_v2(final_priority_score);
CREATE INDEX IF NOT EXISTS idx_competitor_pricing_opp ON competitor_pricing_analyses(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_outreach_strategies_client ON outreach_strategies(client_id);
CREATE INDEX IF NOT EXISTS idx_win_predictions_opp ON win_predictions(opportunity_id);

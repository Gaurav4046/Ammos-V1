-- Database Migration 00023: AMMOS V1 Core Opportunity Intelligence & Multi-Agent Runtime Tables
-- System: AMMOS V1
-- Version: 1.0

CREATE TABLE IF NOT EXISTS opportunity_scoring_configs (
    id VARCHAR(64) PRIMARY KEY,
    weight_technical_capability DOUBLE PRECISION NOT NULL DEFAULT 0.25,
    weight_profitability DOUBLE PRECISION NOT NULL DEFAULT 0.20,
    weight_feasibility DOUBLE PRECISION NOT NULL DEFAULT 0.20,
    weight_client_reliability DOUBLE PRECISION NOT NULL DEFAULT 0.15,
    weight_time_deadline DOUBLE PRECISION NOT NULL DEFAULT 0.10,
    weight_strategic_value DOUBLE PRECISION NOT NULL DEFAULT 0.10,
    accept_threshold DOUBLE PRECISION NOT NULL DEFAULT 75.0,
    manual_review_threshold DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    updated_by VARCHAR(128),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS opportunity_decision_logs (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    source VARCHAR(64) NOT NULL,
    source_url VARCHAR(512),
    budget_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    estimated_effort_hours DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    actual_effort_hours DOUBLE PRECISION,
    actual_profit_usd DOUBLE PRECISION,
    composite_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    decision VARCHAR(32) NOT NULL,
    human_decision VARCHAR(32),
    human_decided_by VARCHAR(128),
    outcome_status VARCHAR(32),
    score_breakdown_json JSONB,
    ai_intelligence_json JSONB,
    explanation TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_opp_decision_logs_opp ON opportunity_decision_logs(opportunity_id);
CREATE INDEX IF NOT EXISTS idx_opp_decision_logs_decision ON opportunity_decision_logs(decision);

CREATE TABLE IF NOT EXISTS agent_execution_records (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64),
    workflow_run_id VARCHAR(64) NOT NULL,
    agent_id VARCHAR(64) NOT NULL,
    agent_role VARCHAR(64) NOT NULL,
    stage_order INT NOT NULL DEFAULT 1,
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    attempts INT NOT NULL DEFAULT 0,
    requires_human_approval BOOLEAN NOT NULL DEFAULT FALSE,
    human_approved BOOLEAN,
    approved_by VARCHAR(128),
    input_payload_json JSONB,
    output_payload_json JSONB,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_agent_exec_run ON agent_execution_records(workflow_run_id);
CREATE INDEX IF NOT EXISTS idx_agent_exec_opp ON agent_execution_records(opportunity_id);
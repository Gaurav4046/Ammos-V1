-- Database Migration 00021: CEO Intelligence & Business Operating System
-- System: AMMOS AI Revenue Operating System
-- Version: 2.0-revenue-os

-- Executive Morning Briefs Table
CREATE TABLE IF NOT EXISTS executive_morning_briefs (
    id VARCHAR(64) PRIMARY KEY,
    brief_date VARCHAR(32) NOT NULL,
    executive_summary_json TEXT NOT NULL,
    priority_list_json TEXT NOT NULL,
    critical_alerts_json TEXT,
    growth_opportunities_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Business Knowledge Graph Nodes Table
CREATE TABLE IF NOT EXISTS business_knowledge_nodes (
    id VARCHAR(64) PRIMARY KEY,
    entity_type VARCHAR(64) NOT NULL,
    entity_id VARCHAR(64) NOT NULL,
    name VARCHAR(255) NOT NULL,
    attributes_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Business Knowledge Graph Edges Table
CREATE TABLE IF NOT EXISTS business_knowledge_edges (
    id VARCHAR(64) PRIMARY KEY,
    source_id VARCHAR(64) NOT NULL,
    target_id VARCHAR(64) NOT NULL,
    relationship_type VARCHAR(64) NOT NULL,
    weight DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Financial Ledger Entries Table
CREATE TABLE IF NOT EXISTS financial_ledger_entries (
    id VARCHAR(64) PRIMARY KEY,
    transaction_type VARCHAR(32) NOT NULL DEFAULT 'INCOME',
    category VARCHAR(64) NOT NULL,
    amount_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    tax_gst_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    net_amount_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Company Health Audits Table
CREATE TABLE IF NOT EXISTS company_health_audits (
    id VARCHAR(64) PRIMARY KEY,
    capacity_score DOUBLE PRECISION NOT NULL DEFAULT 85.0,
    utilization_score DOUBLE PRECISION NOT NULL DEFAULT 75.0,
    agent_risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.1,
    delivery_risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.1,
    revenue_risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.1,
    overall_health_score DOUBLE PRECISION NOT NULL DEFAULT 92.0,
    details_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Business Analytics Snapshots Table
CREATE TABLE IF NOT EXISTS business_analytics_snapshots (
    id VARCHAR(64) PRIMARY KEY,
    metric_category VARCHAR(64) NOT NULL,
    top_performing_json TEXT,
    low_performing_json TEXT,
    conversion_rates_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Prediction Models Table
CREATE TABLE IF NOT EXISTS prediction_models (
    id VARCHAR(64) PRIMARY KEY,
    target_metric VARCHAR(64) NOT NULL,
    period VARCHAR(32) NOT NULL DEFAULT 'NEXT_MONTH',
    predicted_value_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    confidence_score DOUBLE PRECISION NOT NULL DEFAULT 0.85,
    rationale TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Strategic CEO Decisions Table
CREATE TABLE IF NOT EXISTS strategic_ceo_decisions (
    id VARCHAR(64) PRIMARY KEY,
    decision_type VARCHAR(64) NOT NULL,
    recommendation VARCHAR(128) NOT NULL,
    target VARCHAR(128) NOT NULL,
    rationale TEXT NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'PROPOSED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Automation Command Logs Table
CREATE TABLE IF NOT EXISTS automation_command_logs (
    id VARCHAR(64) PRIMARY KEY,
    component VARCHAR(64) NOT NULL,
    queue_depth INT NOT NULL DEFAULT 0,
    active_agents INT NOT NULL DEFAULT 0,
    error_count INT NOT NULL DEFAULT 0,
    warning_count INT NOT NULL DEFAULT 0,
    system_status VARCHAR(32) NOT NULL DEFAULT 'HEALTHY',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Learning Intelligence Insights Table
CREATE TABLE IF NOT EXISTS learning_intelligence_insights (
    id VARCHAR(64) PRIMARY KEY,
    category VARCHAR(64) NOT NULL,
    event_trigger VARCHAR(128) NOT NULL,
    lesson_learned TEXT NOT NULL,
    strategic_recommendations_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indices for performance
CREATE INDEX IF NOT EXISTS idx_knowledge_nodes_type ON business_knowledge_nodes(entity_type);
CREATE INDEX IF NOT EXISTS idx_knowledge_edges_src_tgt ON business_knowledge_edges(source_id, target_id);
CREATE INDEX IF NOT EXISTS idx_financial_ledger_cat ON financial_ledger_entries(category);
CREATE INDEX IF NOT EXISTS idx_strategic_decisions_type ON strategic_ceo_decisions(decision_type);

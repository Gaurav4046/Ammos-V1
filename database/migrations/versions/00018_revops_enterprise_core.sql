-- Database Migration 00018: RevOps Enterprise Core & Business Decision Engine
-- System: AMMOS AI Revenue Operating System
-- Version: 2.0-revenue-os

-- Create Client Status Type (idempotent across repeated migrations / pre-created enums)
DO $$
BEGIN
    CREATE TYPE client_lifecycle_status AS ENUM (
        'LEAD',
        'PROSPECT',
        'QUALIFIED',
        'PROPOSAL',
        'NEGOTIATION',
        'WON',
        'ONBOARDING',
        'ACTIVE',
        'MAINTENANCE',
        'UPSELL',
        'RENEWAL',
        'CLOSED',
        'LOST',
        'DORMANT'
    );
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;

-- Clients Table
CREATE TABLE IF NOT EXISTS clients (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    company VARCHAR(255),
    phone VARCHAR(64),
    status VARCHAR(32) NOT NULL DEFAULT 'LEAD',
    client_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    total_revenue DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Client Timelines Table (Searchable Event Audit Stream)
CREATE TABLE IF NOT EXISTS client_timelines (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64) NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    deal_id VARCHAR(64),
    event_type VARCHAR(64) NOT NULL,
    description TEXT NOT NULL,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(128) DEFAULT 'SYSTEM'
);

-- Followup Tasks Table
CREATE TABLE IF NOT EXISTS followup_tasks (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64) NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    deal_id VARCHAR(64),
    title VARCHAR(255) NOT NULL,
    priority VARCHAR(32) NOT NULL DEFAULT 'MEDIUM',
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    scheduled_at TIMESTAMP WITH TIME ZONE NOT NULL,
    reminder_at TIMESTAMP WITH TIME ZONE,
    escalated BOOLEAN NOT NULL DEFAULT FALSE,
    escalation_level INT NOT NULL DEFAULT 0,
    next_action TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Maintenance Contracts Table (AMC & Support Contracts)
CREATE TABLE IF NOT EXISTS maintenance_contracts (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64) NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    deal_id VARCHAR(64),
    contract_type VARCHAR(64) NOT NULL DEFAULT 'ANNUAL_MAINTENANCE',
    start_date TIMESTAMP WITH TIME ZONE NOT NULL,
    end_date TIMESTAMP WITH TIME ZONE NOT NULL,
    annual_value DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    support_tier VARCHAR(32) NOT NULL DEFAULT 'STANDARD',
    auto_renew BOOLEAN NOT NULL DEFAULT TRUE,
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Upsell Signals Table
CREATE TABLE IF NOT EXISTS upsell_signals (
    id VARCHAR(64) PRIMARY KEY,
    client_id VARCHAR(64) NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    signal_type VARCHAR(64) NOT NULL,
    recommended_offering TEXT NOT NULL,
    estimated_revenue_impact DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    confidence_score DOUBLE PRECISION NOT NULL DEFAULT 0.8,
    status VARCHAR(32) NOT NULL DEFAULT 'DETECTED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Negotiation History Table
CREATE TABLE IF NOT EXISTS negotiation_history (
    id VARCHAR(64) PRIMARY KEY,
    deal_id VARCHAR(64) NOT NULL,
    client_id VARCHAR(64) NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    offer_type VARCHAR(32) NOT NULL,
    amount DOUBLE PRECISION NOT NULL,
    terms TEXT,
    counter_offer_amount DOUBLE PRECISION,
    acceptance_probability DOUBLE PRECISION NOT NULL DEFAULT 0.5,
    strategy_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Business Decisions Table
CREATE TABLE IF NOT EXISTS business_decisions (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64),
    deal_id VARCHAR(64),
    client_id VARCHAR(64) REFERENCES clients(id) ON DELETE SET NULL,
    decision VARCHAR(32) NOT NULL,
    profit_impact DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    risk_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    capacity_usage DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    client_score DOUBLE PRECISION NOT NULL DEFAULT 50.0,
    rationale TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indices for performance & searchability
CREATE INDEX IF NOT EXISTS idx_client_timelines_client_id ON client_timelines(client_id);
CREATE INDEX IF NOT EXISTS idx_client_timelines_event_type ON client_timelines(event_type);
CREATE INDEX IF NOT EXISTS idx_followup_tasks_client_id ON followup_tasks(client_id);
CREATE INDEX IF NOT EXISTS idx_followup_tasks_scheduled ON followup_tasks(scheduled_at);
CREATE INDEX IF NOT EXISTS idx_maintenance_contracts_client ON maintenance_contracts(client_id);
CREATE INDEX IF NOT EXISTS idx_maintenance_contracts_end_date ON maintenance_contracts(end_date);
CREATE INDEX IF NOT EXISTS idx_upsell_signals_client ON upsell_signals(client_id);
CREATE INDEX IF NOT EXISTS idx_business_decisions_decision ON business_decisions(decision);

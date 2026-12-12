-- Database Migration 00020: Autonomous Delivery Intelligence & Business Capability 02
-- System: AMMOS AI Revenue Operating System
-- Version: 2.0-revenue-os

-- Delivery Projects Table
CREATE TABLE IF NOT EXISTS delivery_projects (
    id VARCHAR(64) PRIMARY KEY,
    opportunity_id VARCHAR(64),
    client_id VARCHAR(64),
    project_name VARCHAR(255) NOT NULL,
    project_type VARCHAR(64) NOT NULL DEFAULT 'WEB_APP',
    status VARCHAR(32) NOT NULL DEFAULT 'PLANNED',
    progress_percent DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    start_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    target_completion_date TIMESTAMP WITH TIME ZONE,
    actual_completion_date TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Work Packages (Epics/Features/Tasks) Table
CREATE TABLE IF NOT EXISTS work_packages (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    epic_name VARCHAR(128) NOT NULL,
    feature_name VARCHAR(128) NOT NULL,
    task_title VARCHAR(255) NOT NULL,
    acceptance_criteria TEXT,
    estimated_hours DOUBLE PRECISION NOT NULL DEFAULT 4.0,
    actual_hours DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    priority VARCHAR(32) NOT NULL DEFAULT 'MEDIUM',
    risk_level VARCHAR(32) NOT NULL DEFAULT 'LOW',
    status VARCHAR(32) NOT NULL DEFAULT 'TODO',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- QA Audits Table
CREATE TABLE IF NOT EXISTS qa_audits (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    code_quality_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    architecture_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    performance_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    security_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    doc_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    composite_qa_score DOUBLE PRECISION NOT NULL DEFAULT 90.0,
    issues_detected_json TEXT,
    status VARCHAR(32) NOT NULL DEFAULT 'PASSED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Client Handover Packages Table
CREATE TABLE IF NOT EXISTS handover_packages (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    client_id VARCHAR(64),
    deliverables_json TEXT NOT NULL,
    deployment_guide TEXT NOT NULL,
    warranty_terms TEXT NOT NULL,
    upsell_suggestions_json TEXT,
    status VARCHAR(32) NOT NULL DEFAULT 'PREPARED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Change Requests Table
CREATE TABLE IF NOT EXISTS change_requests (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    requested_by VARCHAR(64) NOT NULL DEFAULT 'CLIENT',
    scope_impact TEXT,
    timeline_impact_days INT NOT NULL DEFAULT 0,
    cost_impact_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Delivery Bugs & Issues Table
CREATE TABLE IF NOT EXISTS delivery_bugs (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    severity VARCHAR(32) NOT NULL DEFAULT 'MEDIUM',
    root_cause TEXT,
    fix_description TEXT,
    is_regression BOOLEAN NOT NULL DEFAULT FALSE,
    status VARCHAR(32) NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Deployment Target Specs Table
CREATE TABLE IF NOT EXISTS deployment_specs (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    target_platform VARCHAR(64) NOT NULL DEFAULT 'VERCEL',
    free_option_json TEXT NOT NULL,
    recommended_paid_option_json TEXT NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'GENERATED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Post Delivery Learning Logs Table
CREATE TABLE IF NOT EXISTS delivery_learning_logs (
    id VARCHAR(64) PRIMARY KEY,
    project_id VARCHAR(64) NOT NULL,
    estimated_hours DOUBLE PRECISION NOT NULL,
    actual_hours DOUBLE PRECISION NOT NULL,
    profit_usd DOUBLE PRECISION NOT NULL,
    client_satisfaction DOUBLE PRECISION NOT NULL DEFAULT 5.0,
    lessons_learned_json TEXT,
    reusable_components_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indices for fast querying
CREATE INDEX IF NOT EXISTS idx_delivery_projects_status ON delivery_projects(status);
CREATE INDEX IF NOT EXISTS idx_work_packages_project ON work_packages(project_id);
CREATE INDEX IF NOT EXISTS idx_qa_audits_project ON qa_audits(project_id);
CREATE INDEX IF NOT EXISTS idx_delivery_bugs_project ON delivery_bugs(project_id);

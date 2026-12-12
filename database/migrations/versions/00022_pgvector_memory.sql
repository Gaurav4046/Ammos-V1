-- Database Migration 00022: PgVector Memory Extension & Semantic Search
-- System: AMMOS AI Revenue Operating System
-- Version: 2.0-revenue-os

-- Activate pgvector Extension for High-Performance Vector Similarity Search
CREATE EXTENSION IF NOT EXISTS vector;

-- Vector Memory Store Table
CREATE TABLE IF NOT EXISTS vector_memories (
    id VARCHAR(64) PRIMARY KEY,
    namespace VARCHAR(64) NOT NULL DEFAULT 'default',
    content TEXT NOT NULL,
    embedding vector(1536),
    metadata_json TEXT,
    token_count INT NOT NULL DEFAULT 0,
    cost_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    provider VARCHAR(64) NOT NULL DEFAULT 'default',
    model VARCHAR(64) NOT NULL DEFAULT 'default',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for Namespace Filtering
CREATE INDEX IF NOT EXISTS idx_vector_memories_namespace ON vector_memories(namespace);

-- HNSW Vector Index for L2 / Cosine Similarity Queries
CREATE INDEX IF NOT EXISTS idx_vector_memories_embedding ON vector_memories USING hnsw (embedding vector_cosine_ops);

-- AI Token Cost Accounting Ledger Table
CREATE TABLE IF NOT EXISTS ai_token_cost_ledger (
    id VARCHAR(64) PRIMARY KEY,
    provider VARCHAR(64) NOT NULL,
    model VARCHAR(64) NOT NULL,
    prompt_tokens INT NOT NULL DEFAULT 0,
    completion_tokens INT NOT NULL DEFAULT 0,
    total_tokens INT NOT NULL DEFAULT 0,
    cost_usd DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    operation VARCHAR(128) NOT NULL DEFAULT 'text_generation',
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_ai_token_cost_created ON ai_token_cost_ledger(created_at);

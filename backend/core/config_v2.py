"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Configuration Layer
Provides Pydantic Settings for Master Brain, Queues, Memory, Event Bus, and Agent Registry.
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Wave1Settings(BaseSettings):
    """Configuration settings for Wave 1 Foundation Components."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Master Brain Configuration
    BRAIN_NAME: str = Field(default="AMMOS_Master_Brain_v2", description="Master Brain Identifier")
    HEARTBEAT_INTERVAL_SECONDS: float = Field(default=5.0, description="Agent heartbeat interval")
    STALE_AGENT_TIMEOUT_SECONDS: float = Field(default=15.0, description="Timeout before agent marked offline")

    # Queue Foundation Configuration
    MAX_QUEUE_RETRIES: int = Field(default=3, description="Max retries before moving task to DLQ")
    RETRY_BACKOFF_FACTOR: float = Field(default=2.0, description="Exponential backoff factor for retries")
    DLQ_MAX_CAPACITY: int = Field(default=1000, description="Maximum capacity of Dead Letter Queue")

    # Memory Layer Configuration
    WORKING_MEMORY_TTL_SECONDS: int = Field(default=3600, description="Default TTL for working memory keys")
    WORKING_MEMORY_MAX_ITEMS: int = Field(default=10000, description="Max keys in working memory")

    # Event Bus & Communication Configuration
    EVENT_BUS_MAX_RETRIES: int = Field(default=3, description="Max retries for event publishing")
    EVENT_BUS_RETRY_BACKOFF: float = Field(default=0.5, description="Backoff delay between bus retries")
    DEFAULT_CORRELATION_ID_PREFIX: str = Field(default="ammos_w1_", description="Correlation ID prefix")

    # Consensus & Decision Engine Configuration
    HIGH_COST_THRESHOLD_USD: float = Field(default=2500.0, description="Threshold triggering 2-agent consensus")
    SCOPE_AMBIGUITY_THRESHOLD: float = Field(default=0.40, description="Max allowed scope ambiguity score")
    MAX_RISK_MULTIPLIER: float = Field(default=1.50, description="Cap on risk pricing factor")


# Global Wave 1 Settings Singleton
wave1_settings = Wave1Settings()

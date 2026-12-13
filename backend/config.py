"""
AI Money Machine OS (AMMOS) - Centralized Environment Configuration
Version: 1.0
Uses Pydantic BaseSettings for strict environment variable validation.
"""

import json
from typing import Any, List, Optional, Union
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from backend.constants import Environment

DEFAULT_INSECURE_SECRET = "change-this-to-a-secure-random-secret-key-min-32-chars"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Core Application Settings
    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    LOG_LEVEL: str = "INFO"
    APP_NAME: str = "AI Money Machine OS"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = DEFAULT_INSECURE_SECRET
    SETUP_BOOTSTRAP_TOKEN: Optional[str] = None
    CEO_PASSWORD_RESET_TOKEN: Optional[str] = None

    # Database Settings (PostgreSQL primary; SQLite+aiosqlite optional for local dev/tests)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/ammos_db"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # Redis Cache & Queue Settings
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_MAX_CONNECTIONS: int = 50

    # Local AI (Ollama) Settings
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"
    OLLAMA_TIMEOUT_SECONDS: float = 120.0
    OLLAMA_EMBEDDING_TIMEOUT_SECONDS: float = 30.0
    OLLAMA_MAX_TOKENS: int = 512

    # Execution Sandbox Security
    ALLOW_UNSAFE_HOST_SANDBOX_FALLBACK: bool = False

    # Cloudflare R2 / S3 / Cloudinary / Supabase Storage & Integrations
    R2_ACCOUNT_ID: Optional[str] = None
    R2_ACCESS_KEY_ID: Optional[str] = None
    R2_SECRET_ACCESS_KEY: Optional[str] = None
    R2_BUCKET_NAME: str = "ammos-assets-dev"
    R2_PUBLIC_DOMAIN: str = "https://assets.yourdigitalbuddy.com"
    CLOUDINARY_CLOUD_NAME: Optional[str] = None
    CLOUDINARY_API_KEY: Optional[str] = None
    CLOUDINARY_API_SECRET: Optional[str] = None
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    N8N_WEBHOOK_URL: Optional[str] = None
    N8N_API_KEY: Optional[str] = None

    # Multi-Model AI Router API Keys
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_PRO_API_KEY: Optional[str] = None
    OPENROUTER_API_KEY: Optional[str] = None
    REPLICATE_API_TOKEN: Optional[str] = None

    # AI Memory & Token Cost Budgeting
    AI_DAILY_BUDGET_USD: float = 10.0
    AI_MONTHLY_BUDGET_USD: float = 100.0

    # External Integrations
    ETSY_API_KEY: Optional[str] = None
    ETSY_SHARED_SECRET: Optional[str] = None
    GUMROAD_ACCESS_TOKEN: Optional[str] = None
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_SUCCESS_URL: str = "http://localhost:3000/proposal?status=paid"
    STRIPE_CANCEL_URL: str = "http://localhost:3000/proposal?status=cancelled"
    RESEND_API_KEY: Optional[str] = None
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CEO_CHAT_ID: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None
    TELEGRAM_WEBHOOK_SECRET: Optional[str] = None

    # Security & CORS Settings (never allow wildcard "*" with credentials)
    ALLOWED_ORIGINS: Union[List[str], str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REQUIRE_LOGIN_FOR_DASHBOARD: bool = False

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _normalize_database_url(cls, v: Any) -> Any:
        if isinstance(v, str):
            val = v.strip()
            if val.startswith("postgres://"):
                return "postgresql+asyncpg://" + val[len("postgres://"):]
            if val.startswith("postgresql://"):
                return "postgresql+asyncpg://" + val[len("postgresql://"):]
        return v

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def _parse_allowed_origins(cls, v: Any) -> List[str]:
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        if isinstance(v, str):
            s = v.strip()
            if not s:
                return ["http://localhost:3000"]
            if s.startswith("["):
                try:
                    parsed = json.loads(s)
                    if isinstance(parsed, list):
                        return [str(x).strip() for x in parsed if str(x).strip()]
                except Exception:
                    pass
            return [item.strip() for item in s.split(",") if item.strip()]
        return ["http://localhost:3000", "http://127.0.0.1:3000"]

    @model_validator(mode="after")
    def _enforce_security_defaults(self):
        if "*" in self.ALLOWED_ORIGINS:
            self.ALLOWED_ORIGINS = [o for o in self.ALLOWED_ORIGINS if o != "*"]
            if not self.ALLOWED_ORIGINS:
                self.ALLOWED_ORIGINS = ["http://localhost:3000"]
        if self.ENVIRONMENT == Environment.PRODUCTION:
            if self.SECRET_KEY == DEFAULT_INSECURE_SECRET or len(self.SECRET_KEY) < 32:
                raise ValueError("Production mode requires a strong SECRET_KEY (>= 32 chars).")
            if self.ALLOW_UNSAFE_HOST_SANDBOX_FALLBACK:
                raise ValueError("ALLOW_UNSAFE_HOST_SANDBOX_FALLBACK must be False in production.")
        return self


# Global Settings Singleton
settings = Settings()

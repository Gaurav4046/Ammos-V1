# AMMOS V1 — System Architecture Documentation

**Version:** 1.0  
**Pre-Change Backup:** `D:/YDB/Backups/ammos_pre_v1_backup.zip`  

---

## 1. High-Level V1 Architecture Overview

AMMOS V1 consolidates the previously split FastAPI entrypoints and unauthenticated v2–v6 endpoints into a single canonical, RBAC-protected backend (`backend.app:app`, re-exported by `backend.main:app`) paired with a TypeScript-verified Next.js 14 / React 18 frontend (`25` App Router pages), `76` SQLAlchemy 2.0 ORM models + `23` SQL migrations, Redis-backed `Q1`–`Q7` task queues with local fallback, Ollama AI (`qwen2.5:7b`) orchestration, and an 8-agent fulfillment pipeline.

```text
Next.js 14 UI (25 pages) ──(Bearer JWT + REST / WebSocket)──> Canonical FastAPI (backend.app:app)
                                                                 │
    ┌────────────────────────┬───────────────────────────────────┼───────────────────────────────┐
    ▼                        ▼                                   ▼                               ▼
Security & Middleware   V1 Core Engines                    Async SQLAlchemy 2.0            Queues & External
- JWT Auth & RBAC      - V1 Opportunity Engine            - 76 ORM Models (00001..00023)  - Redis Lists/PubSub (+Fallback)
- AES-256-GCM Vault    - 8-Agent V1 Orchestrator          - PostgreSQL / SQLite driver     - Ollama (localhost:11434)
- Bounded Rate Limit   - Wave 2-6 Domain Routers          - Alembic + database/migrate.py  - Stripe HMAC / Telegram / R2 / n8n
```

---

## 2. Core Architectural Upgrades Implemented in V1

1. **Canonical Single Entrypoint ([backend/app.py](file:///D:/YDB/Projects/YBD%201Business/backend/app.py), [backend/main.py](file:///D:/YDB/Projects/YBD%201Business/backend/main.py)):**
   - `backend/main.py` re-exports `app` and `create_app` from `backend.app`, ensuring `uvicorn backend.main:app` (Dockerfile) and `uvicorn backend.app:app` run the exact same application.
   - Mounts `lifespan`, tightened `CORSMiddleware` (wildcard `*` stripped), bounded `SimpleRateLimiterMiddleware` (returns `JSONResponse(429)`), `AMMOSBaseException` handler before `global_exception_handler`, `/health` + `/healthz` + `/ready`, root `/ws/execution/{task_id}`, `/api/v1/*`, and all 11 RBAC-protected domain routers.
2. **Database & Migration Architecture ([backend/database.py](file:///D:/YDB/Projects/YBD%201Business/backend/database.py), [database/migrate.py](file:///D:/YDB/Projects/YBD%201Business/database/migrate.py), [alembic.ini](file:///D:/YDB/Projects/YBD%201Business/alembic.ini)):**
   - All `76` tables across migrations `00001`–`00023` now have matching SQLAlchemy 2.0 declarative models using portable `sqlalchemy.Uuid`.
   - `build_async_engine()` supports `postgresql+asyncpg` in production and `sqlite+aiosqlite` for clean-DB integration verification.
3. **Frontend Integration ([frontend/services/api.ts](file:///D:/YDB/Projects/YBD%201Business/frontend/services/api.ts)):**
   - Replaced all `25` single-quoted `'${getBackendHost()}'` bugs with `rootClient` / `apiClient` Axios instances injecting `Authorization: Bearer <token>`.
   - Removed fake client-side `HEALTHY`/`AUTO_ACCEPT`/fake-token fallbacks and rewired `dashboard`, `ai-ops`, `analytics`, `execution`, `proposals`, `settings`, `setup`, `storage`, `repository-health`, and `subscriptions` to live backend endpoints.
4. **Queue, Event Bus & External Integrations:**
   - [queue_manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/queue_manager.py) and [event_bus.py](file:///D:/YDB/Projects/YBD%201Business/backend/events/event_bus.py) use `redis.asyncio` when Redis is online and report `in_memory_fallback` honestly when offline, with idempotency locking and Q6/Q7 retry/DLQ routing.
   - [storage.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/storage.py) supports `LocalStorageProvider`, `R2S3StorageProvider` (`boto3`), and `CloudinaryStorageProvider` cleanly from config.
   - [telegram_bot.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/telegram_bot.py), [n8n_client.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/n8n_client.py), and [supabase_client.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/supabase_client.py) perform real HTTP requests when configured and return `SKIPPED_NOT_CONFIGURED` / `OPTIONAL_NOT_CONFIGURED` when unset.

# AMMOS — Architecture Verification Report

**Audit Date:** 2026-12-03  
**Purpose:** Technical verification of all 14 architectural subsystems specified in Phase 2 against observed implementation.

---

## 1. FastAPI Backend & Split Entrypoint Architecture

AMMOS maintains **two mutually inconsistent FastAPI application entrypoints**:

| Feature / Property | [backend/main.py](file:///D:/YDB/Projects/YBD%201Business/backend/main.py) (Legacy / Dockerfile) | [backend/app.py](file:///D:/YDB/Projects/YBD%201Business/backend/app.py) (Launcher / Tests) | Verification Impact |
| :--- | :--- | :--- | :--- |
| **Total Registered Routes** | **65** (`4` docs + `1` `/health` + `56` v1 HTTP + `4` WS/misc) | **185** (`4` docs + `8` health + `56` v1 HTTP + `2` WS + `115` v2–v6 HTTP) | `Dockerfile` deploys only `main:app`, omitting 115 v2–v6 endpoints. |
| **Lifespan Manager** | None | `lifespan` (`module_registry` startup/shutdown, `MarketplaceScheduler`) | `main:app` skips `MemoryLayer`, `EventBus`, and scheduler initialization. |
| **Rate Limiter (`SimpleRateLimiterMiddleware`)** | Mounted | **Missing** | Even where mounted (`main.py`), [rate_limit.py](file:///D:/YDB/Projects/YBD%201Business/backend/middleware/rate_limit.py#L37) raises `HTTPException` inside `dispatch()` -> causes HTTP 500 in Starlette. |
| **Global Exception Handler** | Mounted (`Exception -> global_exception_handler`) | **Missing** | In `main.py`, `AMMOSBaseException` (401/403/404/422) is caught as generic `Exception` and converted to HTTP 500 + Telegram alert. |
| **CORS Policy** | `ALLOWED_ORIGINS` (`["http://localhost:3000", "http://127.0.0.1:3000", "*"]` with `allow_credentials=True`) | Identical | Wildcard `*` combined with `allow_credentials=True` violates strict CORS standards. |
| **WebSocket Execution Route** | `/ws/execution/{task_id}` (root) + `/api/v1/ws/execution/{task_id}` | `/api/v1/ws/execution/{task_id}` + **`/api/v1/api/v1/ws/execution/{task_id}`** (NO root `/ws/execution/{task_id}`) | [LiveExecutionFeed.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/components/LiveExecutionFeed.tsx) connects to `/ws/execution/{taskId}`, which **404s** against `backend/app.py`. |

### Controller Wiring Bugs Found
- [backend/api/v1/execution.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/execution.py#L37): References `body.deliverables_types`, while `GenerateDeliverablesRequest` defines `deliverable_types` (`AttributeError` at runtime).
- [backend/api/v1/capability_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/capability_engine.py#L64-L69): `get_cde_evaluation` uses `select`, `AgencyCapabilityEvaluation`, and `ResourceNotFoundError` without importing any of them (`NameError` at runtime).
- **115 v2–v6 Domain Routes (`backend/*/api.py`):** Zero authentication or RBAC dependencies attached.

---

## 2. Database Architecture (PostgreSQL & SQLAlchemy 2.0)

- **Claimed vs. Actual Schema:** [README.md](file:///D:/YDB/Projects/YBD%201Business/README.md) states "218 tables across 18 table groups". Actual [database/migrations/versions/](file:///D:/YDB/Projects/YBD%201Business/database/migrations/versions/00001_group_a_identity.sql) contains **22 SQL files defining 73 tables**.
- **ORM Coverage Split:**
  - Migrations `00001`–`00017` (**39 tables**) have SQLAlchemy 2.0 declarative models in [backend/models/](file:///D:/YDB/Projects/YBD%201Business/backend/models/__init__.py) (`identity.py`, `organization.py`, `configuration.py`, `workflow.py`, `research.py`, `opportunity.py`).
  - Migrations `00018`–`00022` (**34 tables**: RevOps `7`, Acquisition `7`, Delivery `8`, CEO Intelligence `10`, PgVector `2`) have **zero SQLAlchemy models and zero database queries**. All 5 corresponding subsystems store runtime data in Python dicts/lists (`_store`, `_clients`, `_nodes`, etc.), losing all state on restart.
- **Migration Runner Gap:** `alembic==1.13.1` is in [requirements.txt](file:///D:/YDB/Projects/YBD%201Business/requirements.txt), yet there is **no `alembic.ini` and no `alembic/` folder**. Deployment scripts call `seed_data.py` directly without applying the 22 SQL migrations.
- **Broken Dependency Stub:** [backend/dependencies.py](file:///D:/YDB/Projects/YBD%201Business/backend/dependencies.py) `get_db_session()` still yields `None` (though active v1 endpoints import `get_db` from `backend/database.py`).
- **Auth Persistence Gap:** [identity_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/identity_service.py) reads/writes `storage/identity_store.json` as primary storage rather than PostgreSQL `users`, `roles`, and `sessions`.

---

## 3. Queues, Background Processing & Inter-Agent Event Bus

- **Redis Completely Unused:** `redis==5.0.3` is declared in `requirements.txt`, and docstrings in [queue_manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/queue_manager.py) and [backend/events/event_bus.py](file:///D:/YDB/Projects/YBD%201Business/backend/events/event_bus.py) reference Redis Streams / `REDIS_URL`, but **zero lines of Python import `redis`**.
- **Duplicate Queue Layers:** Both [queue_foundation.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/queue_foundation.py) (`Q2_INGESTION`..`Q7_ANALYTICS`) and [queue_manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/queue_manager.py) (`Q1`..`Q7` `QueueCategory`) implement separate volatile in-memory `asyncio.Queue`s with no cross-process persistence.
- **Hardcoded Event Subscribers:** [workflow_subscribers.py](file:///D:/YDB/Projects/YBD%201Business/backend/events/workflow_subscribers.py) reacts to `PROPOSAL_ACCEPTED` by invoking `RevOpsService.process_proposal_win` with hardcoded `client_id="cli_acceptance_corp"` and `budget=14500.0`.

---

## 4. AI Agent Runtime, Ollama Integration & Prompts

- **AI Router ([ai_router.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/ai_router.py)):** Only `OllamaAIProvider` is implemented (using `httpx` to `http://localhost:11434/api/generate`, falling back to canned responses when Ollama is down). Although [config.py](file:///D:/YDB/Projects/YBD%201Business/backend/config.py) declares `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, and `REPLICATE_API_TOKEN`, **no provider classes exist** for any of them.
- **Discarded LLM Outputs:** `OllamaAIProvider.generate_client_questions` ignores the LLM response and returns 3 hardcoded strings; [ProposalService.generate_proposal](file:///D:/YDB/Projects/YBD%201Business/backend/services/proposal_service.py#L54-L67) discards `ai_response` and renders a static f-string template.
- **Agent Hierarchy ([agents/](file:///D:/YDB/Projects/YBD%201Business/agents/base_agent.py)):** Documented as 19 departments / ~220 roles, but only 3 concrete agent files exist. Two of the three ([ceo_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/executive/ceo_director.py) and [research_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/research/research_director.py)) fail `AgentMetadata` Pydantic validation because they omit `prompt_id` and pass an undeclared `system_prompt` field.
- **Prompt Registry:** Only 5 `.md` files exist in `prompts/` (`master_system_prompt.md`, `market_research_prompt.md`, `client_comm_prompt.md`, `proposal_generation_prompt.md`, `requirement_analysis_prompt.md`). `master_system_prompt.md` has `version: 1.0` metadata but is only 15 lines of general rules.

---

## 5. External Integrations (n8n, Supabase, Cloudinary, Telegram, Stripe, Connectors)

- **n8n:** **0% implemented.** Zero files, URLs, webhooks, or JSON workflows reference n8n.
- **Supabase:** **0% implemented** as a platform SDK/auth/storage layer (`supabase` package absent; only `DATABASE_URL` comment and a static `subscription_service.py` catalog entry).
- **Cloudinary & Cloudflare R2 (`boto3`):** **0% implemented.** Only local disk storage (`LocalStorageProvider`) is implemented.
- **Telegram ([telegram_bot.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/telegram_bot.py)):** Uses `MOCK_TELEGRAM_BOT_TOKEN`; `send_message`, `send_approval_card`, `send_alert`, and `send_decision_card` log locally and never call `api.telegram.org`.
- **Stripe ([stripe_billing.py](file:///D:/YDB/Projects/YBD%201Business/backend/revops/stripe_billing.py)):** Real `stripe` SDK calls exist inside `try/except`, falling back to simulated checkout URLs when API key is missing/mock, and **unsafely falling back to unsigned `json.loads()`** for webhook payloads when `STRIPE_WEBHOOK_SECRET` is unset/mock.
- **Marketplace Connectors (17 connectors in [backend/marketplace/connectors/](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/connectors/upwork.py)):** Only 5 perform HTTP/scraping calls (`reddit`, `remoteok`, `rss_feed`, `website_scraper`, plus Playwright wrapper); 12 (including `upwork`, `freelancer`, `fiverr`, `toptal`, `linkedin`, `github_bounties`, `gumroad`, `etsy`, `indeed`, `wellfound`, `twitter_x`, `producthunt`) return static hardcoded mock opportunities.

---

## 6. Frontend-Backend Integration Verification

- **Broken URL Interpolation:** **20 fetch calls in [frontend/services/api.ts](file:///D:/YDB/Projects/YBD%201Business/frontend/services/api.ts)** and **5 fetch calls in [frontend/app/settings/page.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/app/settings/page.tsx)** use single quotes `'${getBackendHost()}/...'` instead of backticks, sending literal `'${getBackendHost()}'` strings to `http://localhost:3000/...`!
- **Silent Fake Fallbacks:** When backend calls fail in `api.ts`, `fetchHealthStatus`, `evaluateUniversalOpportunity`, `triggerQAAudit`, etc. catch the error and return **hardcoded fake success payloads** (`status: 'HEALTHY'`, `net_profit: 95.2`, `passed: true`). Similarly, [setup/page.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/app/setup/page.tsx#L85-L109) fabricates a fake `token_first_setup_*` CEO session in `localStorage` if `/api/v1/auth/setup` fails or returns non-2xx.
- **Token Handling:** [AuthContext.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/context/AuthContext.tsx) signs in against `/api/v1/auth/login`, but `api.ts` sends no `Authorization` header on v2–v6 fetches (which only avoids 401s today because v2–v6 backend routers lack auth).
- **Deployment Mismatch:** [Dockerfile](file:///D:/YDB/Projects/YBD%201Business/Dockerfile) starts `backend.main:app`, while [docker-compose.yml](file:///D:/YDB/Projects/YBD%201Business/docker-compose.yml) / [deployment.sh](file:///D:/YDB/Projects/YBD%201Business/deployment/deployment.sh) probe `/healthz` (which only exists on `backend.app:app`) and lack `frontend` / `nginx` container services.

# AMMOS — Prioritized Remaining Work Roadmap

**Objective:** Convert AMMOS from a partially-implemented, dual-architecture prototype into a unified, secure, persistent, and runtime-verified system without unnecessary rewrites.

---

## Phase P0 — Immediate Security Remediation (Must Fix Before Any Network/Demo Exposure)

1. **Lock Down `POST /api/v1/auth/setup`:** Enforce `is_system_initialized()` inside [identity_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/identity_service.py) and return `403 Forbidden` once a CEO exists.
2. **Enforce JWT + Level 7 RBAC Across All Endpoints:**
   - Apply `Depends(get_current_user_context)` and `require_permissions(...)` to all **115 routes** across the 11 v2–v6 domain routers (`backend/*/api.py`).
   - Protect [storage_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/storage_api.py), `/api/v1/auth/verify-pin`, and `/api/v1/settings/*` with server-verified JWT `role` claims (never trust `req.role` from request body).
   - Add `X-Telegram-Bot-Api-Secret-Token` verification on [telegram_webhook.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/telegram_webhook.py).
3. **Unify RBAC Role Names:** Align `IdentityService` (`ADMIN`, `MANAGER`, `EMPLOYEE`) with `ROLE_PERMISSIONS_MAP` in [roles.py](file:///D:/YDB/Projects/YBD%201Business/backend/permissions/roles.py) so every provisioned account resolves real permissions.
4. **Replace Broken Crypto & Hardcoded Secrets:**
   - Replace XOR logic in [security.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/security.py) with `cryptography.fernet.Fernet` or AES-256-GCM bound to `settings.SECRET_KEY`.
   - Fail startup in `ENVIRONMENT=production` if `SECRET_KEY` is still the default placeholder or `< 32` chars.
   - Restrict `ALLOWED_ORIGINS` (remove `"*"` when `allow_credentials=True`).
   - Remove hardcoded PIN checks (`"2026"`, `"1234"`, `"CEO@AMMOS2026!"`) from [settings_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/settings_api.py).
   - Remove non-placeholder Telegram tokens/chat IDs from [deployment/production.env.example](file:///D:/YDB/Projects/YBD%201Business/deployment/production.env.example) and hardcoded UI placeholder keys from `settings/page.tsx` & `notifications/page.tsx`.
5. **Fix Stripe Webhook & Execution Sandbox:**
   - Require `STRIPE_WEBHOOK_SECRET` and always run `stripe.Webhook.construct_event` (remove unsigned `json.loads` fallback).
   - Disable automatic host `subprocess` fallback in [docker_sandbox.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/docker_sandbox.py) in production unless explicitly enabled for local dev.

---

## Phase P1 — Core Architecture Unification & Database Persistence

1. **Unify FastAPI App Entrypoint:** Consolidate [backend/main.py](file:///D:/YDB/Projects/YBD%201Business/backend/main.py) and [backend/app.py](file:///D:/YDB/Projects/YBD%201Business/backend/app.py) into a single canonical app with `lifespan`, `/healthz` + `/ready`, `AMMOSBaseException` handler + generic `Exception` handler, fixed `RateLimiterMiddleware` (returning `JSONResponse(429)` + bounded TTL/LRU storage), and root `/ws/execution/{task_id}` (eliminating `/api/v1/api/v1/ws/...`).
2. **Fix Immediate Controller Runtime Errors:**
   - Fix `body.deliverables_types` -> `body.deliverable_types` in [backend/api/v1/execution.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/execution.py#L37).
   - Add missing `select`, `AgencyCapabilityEvaluation`, `ResourceNotFoundError` imports in [capability_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/capability_engine.py).
   - Remove deprecated stub `get_db_session()` in [dependencies.py](file:///D:/YDB/Projects/YBD%201Business/backend/dependencies.py).
3. **Complete SQLAlchemy Models & Persistence (Eliminate In-Memory Silos):**
   - Configure Alembic (`alembic.ini` + `alembic/env.py`) or an explicit ordered SQL migration runner for `00001`–`00022`.
   - Create ORM models and repository queries for migrations `00018`–`00022` (34 tables: RevOps, Acquisition, Delivery, CEO Intelligence, PgVector `vector_memories` & `ai_token_cost_ledger`).
   - Migrate `IdentityService` from `storage/identity_store.json` to PostgreSQL `users`, `roles`, and `sessions`.
4. **Implement Real Redis Queues & Event Bus:**
   - Connect `queue_manager.py` / `queue_foundation.py` (merge into one queue module) and `event_bus.py` to `redis.asyncio` using `settings.REDIS_URL`, with real dead-letter (`Q7`) retry workers.
   - Replace hardcoded `cli_acceptance_corp` / `\$14,500` in [workflow_subscribers.py](file:///D:/YDB/Projects/YBD%201Business/backend/events/workflow_subscribers.py) with event payload data.

---

## Phase P2 — Real AI, Execution & External Integrations

1. **Fix AI Router & Agents:**
   - Fix `AgentMetadata` schema args (`prompt_id`, remove invalid `system_prompt`) in [ceo_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/executive/ceo_director.py) and [research_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/research/research_director.py).
   - Stop discarding Ollama outputs in `generate_client_questions` and `ProposalService.generate_proposal`.
   - Implement concrete provider classes for any cloud LLM providers kept in `config.py` (or trim dead config keys) and decide whether remaining logical roles in `docs/` are needed.
2. **Implement Real External Services (or Scoped Feature Flags):**
   - **Telegram:** Replace `MOCK_TELEGRAM_BOT_TOKEN` in [telegram_bot.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/telegram_bot.py) with real async `httpx` calls to `api.telegram.org` + persistent pending-approval callbacks.
   - **Object Storage:** Wire `boto3` for Cloudflare R2 / S3 / MinIO in [storage.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/storage.py) (or remove unused `boto3` & update docs if local-only).
   - **n8n & Supabase:** Either build actual n8n webhook/workflow integration and Supabase client modules OR explicitly remove them from architecture/UI claims.
   - **Delivery QA & Handover:** Replace hardcoded QA default averaging and fake `.zip` links with real AST/lint/test execution + actual `zipfile` / artifact bundling.
   - **Marketplace Connectors:** Implement real feeds/APIs for priority platforms and clearly mark/disable unimplemented mock connectors so mock data never pollutes live revenue metrics.

---

## Phase P3 — Frontend Repairs & DevOps Alignment

1. **Fix Single-Quoted URLs (`25` locations):** Convert `'${getBackendHost()}/...'` to backtick template literals across [frontend/services/api.ts](file:///D:/YDB/Projects/YBD%201Business/frontend/services/api.ts) (`20` occurrences) and [frontend/app/settings/page.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/app/settings/page.tsx) (`5` occurrences).
2. **Eliminate Fake Fallbacks & Static Pages:**
   - Remove synthetic `HEALTHY`/`AUTO_ACCEPT`/fake-token fallbacks from `api.ts` and `setup/page.tsx`; surface real API errors.
   - Inject JWT `Authorization` headers in all `api.ts` requests.
   - Connect `dashboard`, `execution`, `proposals`, `proposal`, `ai-ops`, `analytics`, and `timeline` pages to live endpoints instead of `setTimeout`/hardcoded arrays.
   - Configure `.eslintrc.json` and run `npm run lint` + `npm run build`.
3. **Fix Docker & Deployment Pipelines:**
   - Point [Dockerfile](file:///D:/YDB/Projects/YBD%201Business/Dockerfile) to the unified `app:app` entrypoint matching `/healthz`.
   - Fix `JWT_SECRET` -> `SECRET_KEY` in [docker-compose.yml](file:///D:/YDB/Projects/YBD%201Business/docker-compose.yml).
   - Add `frontend` and `nginx` services to compose and wire SQL migrations into [deployment.sh](file:///D:/YDB/Projects/YBD%201Business/deployment/deployment.sh) / [deployment.ps1](file:///D:/YDB/Projects/YBD%201Business/deployment/deployment.ps1).
4. **Upgrade Vulnerable Dependencies:** Upgrade `python-jose` (migrate to `PyJWT`), `fastapi`/`starlette`, `passlib`/`bcrypt`, `next`, and `axios` after running dependency compatibility tests.

---

## Phase P4 — End-to-End Runtime Verification

1. Start PostgreSQL (+ `pgvector`), Redis, Ollama (`qwen2.5:7b`), Docker daemon, and Playwright Chromium in a staging environment.
2. Remove the deprecated `event_loop` fixture in [tests/conftest.py](file:///D:/YDB/Projects/YBD%201Business/tests/conftest.py) for `pytest-asyncio 1.4.0` compatibility, and add an integration test profile running against **real PostgreSQL & Redis** (instead of `SharedMockAsyncSession`).
3. Execute full `pytest` suite (`192+` tests), live FastAPI + Next.js E2E smoke tests, Stripe test-mode webhook replay, and security regression suite.

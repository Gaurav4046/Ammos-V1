# AMMOS V1 — Final Host-Level Production Verification Report

**Verification Date:** 2026-12-03  
**Workspace:** `D:\YDB\Projects\YBD 1Business`  
**Canonical Backend Entrypoint:** `backend.app:app`  
**Overall Readiness Verdict:** **NOT YET PRODUCTION READY**  

> [!IMPORTANT]
> AMMOS V1 **cannot** be declared production-ready until the blocked mandatory host infrastructure services (**PostgreSQL** and **Redis**) are started and verified live on target infrastructure, **Ollama** default timeouts (`15s` / `25s`) are adjusted (or GPU-accelerated) so CPU inference does not trigger fallback on unmodified defaults, and the remaining legacy fallback paths (`MOCK_TG_MSG_101` in `backend/proposal/manager.py`, hardcoded leads in legacy connectors such as `upwork.py`) are cleaned up.

---

## Executive Summary Matrix (11 Mandatory Checks)

| # | Verification Check | Classification | Primary Evidence |
|---|---|---|---|
| 1 | Start PostgreSQL and verify all 76 database tables | **BLOCKED** | Docker Desktop daemon & native `psql` unavailable in host session |
| 2 | Start Redis and verify real queue operations | **BLOCKED** | Docker Desktop daemon & native `redis-server` unavailable in host session |
| 3 | Start n8n and verify an actual workflow execution | **PASS** | Live `n8n` `2.0.3` webhook `ammos-v1-hook` dispatched via `n8n_client` (`status='success'`, `count=1`) |
| 4 | Start Ollama and test complete multi-agent pipeline without fallback | **FAIL** *(default config)* / **CONDITIONAL PASS** *(180s override)* | Unmodified defaults fell back (`capability_decomposer_fallback`); with `timeout=180.0`, 3 agent stages ran live `qwen2.5:7b` (`230.28s`) while `evaluate_opportunity` still fell back (`max_tokens=60`) |
| 5 | Run complete FastAPI backend | **PASS** *(SQLite-backed)* | Live `uvicorn backend.app:app` served `/healthz` (`200`), auth, RBAC, discovery, pipeline; fixed `get_connector(cid)` bug in `v1_engine.py:233` |
| 6 | Run Next.js production build and fix all build errors | **PASS** | `npm run build` exited `0`, `✓ Compiled successfully`, `✓ Generating static pages (28/28)` |
| 7 | Start production frontend and verify backend connectivity | **PASS** | Live `npx next start -p 3011` served 7 routes `200`; live CORS preflight `200` (`http://localhost:3000`) |
| 8 | Test authentication, CEO bootstrap, and all RBAC roles | **PASS** | Unauth `401`; isolated fresh-DB `/setup` -> `200` (`CEO`) -> re-lock `403` -> `/login` `200`; all 5 RBAC roles verified live |
| 9 | Test Opportunity Discovery -> Scoring -> Approval -> Agents -> Testing -> Delivery | **PASS** *(SQLite/non-Docker)* | Live HTTP flow returned `DISCOVER 200` -> `EVAL 201 (92.52)` -> `PIPELINE 201 (RELEASED_APPROVED, qa=95.0, ZIP)`; Docker sandbox stayed fail-closed |
| 10 | Verify persistent database records and audit logs | **PASS (SQLite)** / **BLOCKED (PostgreSQL)** | Live HTTP query confirmed `evaluations=5` and `agent_audit_stages=6` persisted in SQLite (`76` tables) |
| 11 | Verify no mock response is reported as real execution | **FAIL** *(transparency gaps)* | V1 engines label fallbacks honestly, but `backend/proposal/manager.py` still emits `MOCK_TG_MSG_101` and legacy connectors (e.g., `upwork.py`) return static leads |

---

## Detailed Check-by-Check Findings & Evidence

### 1. PostgreSQL Startup & 76-Table Schema Verification — **BLOCKED**
- **Reason Blocked:** `where.exe psql` found no native PostgreSQL installation on Windows. `docker.exe` (`v29.1.3`) is installed, `wsl -l -v` shows `docker-desktop` (`Stopped`), and Windows service `com.docker.service` is `Stopped` (`Manual`). Launching `Docker Desktop.exe` in this non-elevated/non-interactive session failed to expose `//./pipe/dockerDesktopLinuxEngine`.
- **Partial Local Schema Evidence (Non-PostgreSQL):** Running `database.migrate.run_clean_migrations(..., use_raw_sql_on_postgres=False)` against `sqlite+aiosqlite` created and verified `DB_INIT_TABLES: 76`. Actual PostgreSQL DDL execution (`00001`–`00023`), PostgreSQL constraint enforcement, and `asyncpg` pooling on port `5432` remain **BLOCKED / NOT VERIFIED**.

### 2. Redis Startup & Real Queue Operations — **BLOCKED**
- **Reason Blocked:** `where.exe redis-server` found no native Redis binary on Windows, and the Docker Desktop daemon could not be started to launch a Redis (`6379`) container.
- **Impact:** Live `redis.asyncio` / Celery / `queue_manager.py` push/pop and pub/sub operations against a real Redis server remain **BLOCKED / NOT VERIFIED**.

### 3. Live n8n Startup & Actual Workflow Execution — **PASS**
- **Verification Method:** Started native `n8n` (`v2.0.3`, `C:\Users\Lenovo\AppData\Roaming\npm\n8n.cmd`) on `http://127.0.0.1:5678` using an isolated `N8N_USER_FOLDER` with `DB_SQLITE_POOL_SIZE=4` (`verify_n8n.py`).
- **Observed Results:**
  - `GET /rest/settings` ready (`N8N_SERVER_UP: True`) -> owner setup (`200`) -> session login (`200`).
  - Created webhook workflow `id: "vXgQD3HRj3Mf8ysh"` (`POST /rest/workflows` -> `200`) and activated it (`POST /rest/workflows/vXgQD3HRj3Mf8ysh/activate` -> `200`, `active: true`).
  - Invoked AMMOS client `backend.integrations.n8n_client.n8n_client.trigger_workflow("ammos-v1-hook", {"event": "V1_HOST_VERIFY", "ok": True})` -> returned `{'status': 'DISPATCHED', 'workflow': 'ammos-v1-hook', 'http_status': 200}`.
  - Verified actual execution history via `GET /rest/executions?workflowId=vXgQD3HRj3Mf8ysh` -> `id='1'`, `mode='webhook'`, `status='success'`, `count=1`.
- **Caveat / Finding:** Only [n8n_client.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/n8n_client.py) exists in the repo; no pre-exported `.json` n8n workflows are shipped in the workspace, and `n8n` CLI `import:workflow` hit SQLite mutex locks (`Timeout waiting for lock SqliteWriteConnectionMutex`) on this Windows setup unless workflows are imported/created via the running server REST API.

### 4. Ollama Multi-Agent Execution Without Deterministic Fallback — **FAIL (Default Config) / CONDITIONAL PASS (Overridden Timeout)**
- **Host Observation:** `ollama ps` confirmed `qwen2.5:7b` (`5.1 GB`) runs on **100% CPU** on this host, yielding `34.5s–46.5s` latency per completion.
- **Unmodified Production Behavior (`FAIL`):**
  - [ai_router.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/ai_router.py) defaults to `timeout=15.0` and [v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/v1_engine.py) defaults to `timeout=25.0`.
  - Under live HTTP testing (`verify_live_stack.py`) with unmodified defaults, `POST /api/v1/v1-opportunity/evaluate` fell back to `ai_driver=capability_decomposer_fallback` due to CPU latency exceeding timeout.
- **Strict No-Fallback Test (`verify_ollama_no_fallback.py`, `timeout=180.0`, `max_tokens=60`):**
  - Wrappers rejected any `[OFFLINE_FALLBACK]` output with `AssertionError`.
  - All 3 LLM-driven pipeline stages completed genuine `qwen2.5:7b` generation without `[OFFLINE_FALLBACK]`:
    - `v1_requirement_analysis`: `45,686.85 ms` (`len=302`)
    - `v1_planning`: `34,500.19 ms` (`len=257`)
    - `v1_development`: `46,485.49 ms` (`len=287`)
    - Pipeline completed in `230.28s` (`status=RELEASED_APPROVED`).
  - Inside that same run, `v1_opportunity_engine.evaluate_opportunity` still logged `driver=capability_decomposer_fallback` (`score=87.11`) because `max_tokens=60` truncated the structured JSON response.

### 5. Complete FastAPI Backend Execution — **PASS (SQLite-Backed)**
- **Bug Found & Fixed During Verification:** Live HTTP testing caught an `AttributeError` (`HTTP 500`) in [v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/v1_engine.py#L233), where `connector_registry.get(cid)` was called instead of `connector_registry.get_connector(cid)`. Fixed to `connector_registry.get_connector(cid)`.
- **Verified Behavior Post-Fix:**
  - `uvicorn backend.app:app --host 127.0.0.1 --port 8011` booted cleanly (`SERVERS_UP: backend=True (rc=None)`).
  - `/healthz` returned `200`, CORS preflight returned `200`, authenticated and RBAC-guarded endpoints functioned cleanly.
  - Post-edit E2E suite `pytest tests/e2e/test_v1_end_to_end.py -q` passed (`4 passed in 107.17s`).
  - Note: Runtime verification ran against `sqlite+aiosqlite` due to Check #1 blocker.

### 6. Next.js Production Build (`npm run build`) — **PASS**
- **Command Run:** `cd frontend; $env:NEXT_TELEMETRY_DISABLED='1'; npm run build` (`BypassSandbox: true`).
- **Result:** Exit code `0`, `✓ Compiled successfully`, `✓ Generating static pages (28/28)`. Zero compilation or static page errors.

### 7. Production Frontend Startup & Backend Connectivity — **PASS**
- **Frontend Server:** `npx next start -p 3011 -H 127.0.0.1` booted cleanly (`frontend=True`).
- **Verified Production Routes (`HTTP 200`):**
  - `/login` (`11,737` bytes)
  - `/setup` (`11,871` bytes)
  - `/dashboard` (`6,852` bytes)
  - `/acquisition` (`6,864` bytes)
  - `/execution` (`6,852` bytes)
  - `/proposals` (`6,852` bytes)
  - `/settings` (`6,592` bytes)
- **CORS / Backend Connectivity:** `OPTIONS http://127.0.0.1:8011/api/v1/auth/login` with `Origin: http://localhost:3000` returned `200` and `access-control-allow-origin: http://localhost:3000`.
- **Scope Note:** Route rendering and CORS connectivity were verified via HTTP probes; full browser UI click-through automation was not executed in this pass.

### 8. Authentication, CEO Bootstrap & All RBAC Roles — **PASS**
- **Unauthenticated Rejection:** `GET /api/v1/ceo/dashboard` without token returned `401`.
- **CEO Bootstrap Verification (`verify_ceo_bootstrap.py` on isolated temp DB & `IDENTITY_STORE_FILE`):**
  - `GET /api/v1/auth/setup-status` -> `initialized: False`.
  - `POST /api/v1/auth/setup` -> `200` (`role=CEO`).
  - Repeat `POST /api/v1/auth/setup` -> `403` (`System is already initialized. First-run CEO setup is locked.`).
  - `POST /api/v1/auth/login` -> `200` JWT issued; `GET /api/v1/auth/me` -> `200` (`ceo-boot@ammos.local`, `CEO`).
  - Existing host `storage/identity_store.json` check on live `uvicorn`: `/setup-status` -> `{'initialized': True}` and `/setup` -> `403`.
- **Live HTTP RBAC Matrix Across All 5 Roles (`verify_live_stack.py`):**

| Role | `POST /api/v1/v1-opportunity/evaluate` | `PUT /api/v1/v1-opportunity/weights` | `GET /api/v1/ceo/dashboard` |
|---|---|---|---|
| `VIEWER` | `403` | `403` | `403` |
| `EMPLOYEE` | `201` | `403` | `403` |
| `MANAGER` | `201` | `403` | `403` |
| `ADMIN` | `201` | `200` | `200` |
| `CEO` | `201` | `200` | `200` |

### 9. Complete Opportunity Discovery -> Scoring -> Approval -> Agents -> Testing -> Delivery Workflow — **PASS (SQLite / Non-Docker Caveats)**
- **Live HTTP Execution (`task-886`):**
  1. `POST /api/v1/v1-opportunity/discover` (`{"sources": ["remoteok"], "limit_per_source": 2}`) -> `200`, `count=2`.
  2. `POST /api/v1/v1-opportunity/evaluate` -> `201`, `decision=ACCEPT_CANDIDATE`, `composite_score=92.52`, `ai_driver=capability_decomposer_fallback` (default timeout fallback on CPU Ollama).
  3. `POST /api/v1/agents/pipeline/run` (`human_approved_opportunity=True`, `human_approved_delivery=True`) -> `201`, `status=RELEASED_APPROVED`, `qa_score=95.0`, generated `zip=v1_deliveries/norm_04ad2d66947f_run_v1_8bb63857fe.zip`.
- **Post-Fix Pytest E2E:** `tests/e2e/test_v1_end_to_end.py` -> `4 passed in 107.17s`.
- **Environment Caveat:** Untrusted code container execution via [docker_sandbox.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/docker_sandbox.py) remained fail-closed (`DOCKER_UNAVAILABLE`) because Docker Desktop was down.

### 10. Persistent Database Records & Audit Logs — **PASS (SQLite) / BLOCKED (PostgreSQL)**
- **Live HTTP Persistence Verification:** After completing Check #9 against the live `uvicorn` server, queried persistence endpoints returned:
  - `GET /api/v1/v1-opportunity/evaluations` -> `evaluations=5` persisted records.
  - `GET /api/v1/agents/executions/{workflow_run_id}` -> `agent_audit_stages=6` persisted stage audit records.
- **Limitation:** Verified on `sqlite+aiosqlite` (76-table schema); PostgreSQL persistence remains **BLOCKED** pending Check #1.

### 11. Mock Response & Fallback Transparency Audit — **FAIL (Remaining Legacy Paths)**
- **Clean / Honest Components Verified:**
  - [settings_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/settings_api.py): masks configured keys or returns `NOT_CONFIGURED`.
  - [telegram_bot.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/telegram_bot.py) & [n8n_client.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/n8n_client.py): return `SKIPPED_NOT_CONFIGURED` when credentials/URLs are unset.
  - [supabase_client.py](file:///D:/YDB/Projects/YBD%201Business/backend/integrations/supabase_client.py): returns `OPTIONAL_NOT_CONFIGURED` when unset.
  - [stripe_billing.py](file:///D:/YDB/Projects/YBD%201Business/backend/revops/stripe_billing.py): enforces `stripe.WebhookSignature.verify_header` and refuses mock secrets.
  - [docker_sandbox.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/docker_sandbox.py): fails closed (`DOCKER_UNAVAILABLE`) without pretending Docker executed.
  - [v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/v1_engine.py): labels deterministic fallback explicitly (`ai_driver="capability_decomposer_fallback"`).
- **Remaining Gaps Observed:**
  1. [proposal/manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/proposal/manager.py#L135-L139) (legacy proposal manager) still assigns `"MOCK_TG_MSG_101"` if Telegram returns falsy or raises an exception.
  2. Legacy marketplace connectors such as [upwork.py](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/connectors/upwork.py#L32-L64) remain registered in `ConnectorRegistry` (`count=17`) and return static `raw_leads` without live HTTP fetches (excluded from V1's default `APPROVED_PUBLIC_SOURCES`).
  3. [remoteok.py](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/connectors/remoteok.py#L66-L79) and [rss_feed.py](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/connectors/rss_feed.py#L71-L85) return a static fallback item on HTTP failure, tagged `normalized_metadata={"fetched_live": False}`.
  4. [ai_router.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/ai_router.py#L56) returns `"[OFFLINE_FALLBACK] ..."` strings on `ReadTimeout` (`15s` default), which is frequently triggered by CPU-only `qwen2.5:7b` (`34.5s–46.5s`).

---

## Remaining Actions Required Before Production Sign-Off

1. **Start Docker Desktop (Elevated/Interactive Windows Session)** and start **PostgreSQL (`5432`)**, **Redis (`6379`)**, and Docker sandbox containers:
   - Run `database/migrate.py` cleanly against live PostgreSQL (`postgresql+asyncpg://...`) and verify all `76` tables in `pg_tables`.
   - Execute real `redis.asyncio` queue & pub/sub verification (`LPUSH` / `BRPOP` / Celery tasks) against live Redis.
   - Verify untrusted code execution in ephemeral `python:3.11-slim` Docker containers.
2. **Tune Ollama / LLM Runtime for Production SLA:**
   - Either enable GPU acceleration for Ollama / switch to a faster model so responses return in `<15s`, OR raise `OLLAMA_TIMEOUT_SECONDS` (e.g., `>= 90s`) in [ai_router.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/ai_router.py) and [v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/v1_engine.py) so unmodified production requests do not drop into `[OFFLINE_FALLBACK]`.
3. **Eliminate Remaining Mock Artifacts:**
   - Replace `"MOCK_TG_MSG_101"` in [proposal/manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/proposal/manager.py#L135-L139) with `None` / explicit `TELEGRAM_SKIPPED` state.
   - Disable or clearly reject non-live legacy connectors (e.g., `upwork.py`) from discovery endpoints unless authenticated API credentials are supplied.

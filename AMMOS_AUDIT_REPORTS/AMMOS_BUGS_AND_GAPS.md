# AMMOS — Bugs, Security Vulnerabilities & Architectural Gaps Register

**Audit Date:** 2026-12-03  
**Policy:** Strict non-disclosure (actual token/password literals found in config templates are redacted).

---

## 1. Critical Security Vulnerabilities

| ID | Severity | Location | Exact Issue & Exploitation / Risk |
| :--- | :---: | :--- | :--- |
| **SEC-01** | **CRITICAL** | [identity_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/identity_service.py#L75-L139), [auth.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/auth.py#L75-L98) | **Unrestricted CEO Account Creation:** `POST /api/v1/auth/setup` calls `create_first_ceo_account()`, which **never checks `is_system_initialized()`**. Any unauthenticated attacker can register a new `CEO` account (`is_superuser=True`) and receive a valid 7-day CEO JWT at any time. |
| **SEC-02** | **CRITICAL** | `backend/*/api.py` (all 11 routers) | **115 Unauthenticated Domain Endpoints:** All routes under `/api/v2/opportunities`, `/api/v3/requirements`, `/api/v4/proposals`, `/api/v5/executions`, `/api/v6/marketplace`, `/api/v1/revops`, `/api/v1/acquisition`, `/api/v1/delivery`, `/api/v1/ceo`, `/api/v2/capability`, and `/api/v2/kare` lack `get_current_user_context` and `require_permissions`. |
| **SEC-03** | **CRITICAL** | [storage_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/storage_api.py#L22-L67) | **Unauthenticated Storage Cleanup & Body-Spoofed Role:** `GET /classification`, `POST /owner-decision`, and `POST /cleanup` have no auth dependency; `/cleanup` checks `req.role != "CEO"` using user-supplied JSON body instead of JWT claims, enabling arbitrary file deletion. |
| **SEC-04** | **CRITICAL** | [security.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/security.py#L12-L34) | **Broken "AES-256" Encryption Engine:** `SecretEncryptionEngine` performs repeating-key XOR with a 32-byte SHA-256 digest of `os.environ.get("JWT_SECRET", "ammos_master_security_encryption_key_2026")`, not AES-256-GCM/Fernet. Trivially broken via known-plaintext attack. |
| **SEC-05** | **CRITICAL** | [deployment/production.env.example](file:///D:/YDB/Projects/YBD%201Business/deployment/production.env.example#L28-L29) | **Non-Placeholder Credential Committed in Template:** `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CEO_CHAT_ID` contain real-looking numeric/token values inside version-controlled template file (values withheld). |
| **SEC-06** | **HIGH** | [stripe_billing.py](file:///D:/YDB/Projects/YBD%201Business/backend/revops/stripe_billing.py#L149-L166) | **Unsigned Stripe Webhook Bypass:** When `STRIPE_WEBHOOK_SECRET` is empty/mock, `verify_and_construct_event()` skips `stripe.Webhook.construct_event` and returns raw `json.loads(payload)` as verified whenever `Stripe-Signature` is non-empty. |
| **SEC-07** | **HIGH** | [roles.py](file:///D:/YDB/Projects/YBD%201Business/backend/permissions/roles.py), [identity_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/identity_service.py#L228-L250) | **RBAC Role Vocabulary Mismatch:** `create_user()` accepts `ADMIN`, `MANAGER`, `EMPLOYEE`, while `ROLE_PERMISSIONS_MAP` defines `CEO`, `ADMINISTRATOR`, `DEPARTMENT_DIRECTOR`, `AI_AGENT`, `VIEWER`. Provisioned users silently receive `[]` permissions on RBAC-guarded endpoints. |
| **SEC-08** | **HIGH** | [settings_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/settings_api.py#L64) | **Hardcoded Backdoor PINs:** `GET /api/v1/settings/secrets` accepts hardcoded PINs (`"2026"`, `"CEO@AMMOS2026!"`, `"1234"`) rather than verifying user credentials/hashed PINs. |
| **SEC-09** | **HIGH** | [telegram_webhook.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/telegram_webhook.py), [auth.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/auth.py#L261) | **Unauthenticated Webhook & PIN Endpoint:** `/api/v1/telegram/webhook`, `/send_card`, and `/test-alert` lack Telegram secret-token header checks and JWT auth; `/api/v1/auth/verify-pin` also lacks JWT auth. |
| **SEC-10** | **HIGH** | [config.py](file:///D:/YDB/Projects/YBD%201Business/backend/config.py#L25,L73), [docker-sandbox.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/docker_sandbox.py#L148-L163) | **Default `SECRET_KEY`, Permissive CORS & Host Code Execution:** Default `SECRET_KEY` placeholder in `config.py`, `ALLOWED_ORIGINS` includes `"*"` alongside `allow_credentials=True`, and `DockerSandboxRunner` executes untrusted code on the host Python interpreter when Docker is offline (filterable only via brittle string blocklist `FORBIDDEN_COMMANDS`). |
| **SEC-11** | **MEDIUM** | [requirements.txt](file:///D:/YDB/Projects/YBD%201Business/requirements.txt), [frontend/package.json](file:///D:/YDB/Projects/YBD%201Business/frontend/package.json) | **Dependency Risks & Unused Packages:** `python-jose==3.3.0` (known CVEs / unmaintained), `fastapi==0.110.0` / `starlette==0.36.3` (multipart/range CVEs), `passlib==1.7.4` paired with `bcrypt==5.0.0` (compatibility break), `next==14.1.0` & `axios==1.6.7` (known older advisories). |

---

## 2. Critical & High Functional Bugs

1. **`NameError` in CDE Lookup ([capability_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/capability_engine.py#L64-L69)):** `get_cde_evaluation()` calls `select(...)`, `AgencyCapabilityEvaluation`, and `ResourceNotFoundError`, none of which are imported in the module.
2. **`AttributeError` in Deliverable Generation ([backend/api/v1/execution.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/execution.py#L37)):** Accesses `body.deliverables_types`, but Pydantic model `GenerateDeliverablesRequest` defines `deliverable_types` (singular).
3. **25 Single-Quoted Frontend API URLs ([api.ts](file:///D:/YDB/Projects/YBD%201Business/frontend/services/api.ts), [settings/page.tsx](file:///D:/YDB/Projects/YBD%201Business/frontend/app/settings/page.tsx)):** Lines 26, 54, 63, 91, 139, 148, 233, 242, 261, 270, 289, 298, 336, 345, 354, 363, 372, 393, 404, 415 in `api.ts` and lines 68, 92, 134, 166, 199 in `settings/page.tsx` use single quotes `'${getBackendHost()}/...'`, breaking template interpolation and firing requests to literal invalid paths.
4. **Silent Fake Frontend Responses (`api.ts`, `setup/page.tsx`, `dashboard/page.tsx`):** Failed network requests return synthetic green data (`HEALTHY`, `AUTO_ACCEPT`, fake CEO `localStorage` tokens), masking backend outages.
5. **Broken WebSocket Route in `backend/app.py` ([router.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/router.py), [app.py](file:///D:/YDB/Projects/YBD%201Business/backend/app.py)):** Mounts `/api/v1/api/v1/ws/execution/{task_id}` (doubled prefix) and omits root `/ws/execution/{task_id}` expected by `LiveExecutionFeed.tsx`.
6. **Rate Limiter Crashes with HTTP 500 ([rate_limit.py](file:///D:/YDB/Projects/YBD%201Business/backend/middleware/rate_limit.py#L37)):** Raising `HTTPException` inside Starlette `BaseHTTPMiddleware.dispatch` triggers an unhandled 500 instead of returning a `JSONResponse(429)`. Additionally, `self.request_logs` is an unbounded dict that leaks memory per IP.
7. **Exception Handler Overrides Auth Errors ([backend/main.py](file:///D:/YDB/Projects/YBD%201Business/backend/main.py#L51)):** Only `Exception` is registered (not `AMMOSBaseException`), converting custom 401/403/404 responses into 500 errors.
8. **Broken Agent Factory Functions ([ceo_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/executive/ceo_director.py), [research_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/research/research_director.py)):** Omit required `prompt_id` and pass invalid `system_prompt` kwarg to `AgentMetadata`, causing Pydantic `ValidationError` whenever instantiated.
9. **LLM Output Discarded ([ai_router.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/ai_router.py), [proposal_service.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/proposal_service.py#L54-L67)):** `generate_client_questions` and `ProposalService.generate_proposal` overwrite/ignore Ollama outputs with static strings.
10. **Non-Functional Hash Duplicate Detection ([storage_manager.py](file:///D:/YDB/Projects/YBD%201Business/backend/services/storage_manager.py#L55)):** Declares `file_hashes` dict but never hashes files, so `DUPLICATE` classification never triggers.
11. **Non-Functional Handover ZIP & QA Engines ([qa_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/delivery/qa_engine.py), [handover_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/delivery/handover_engine.py)):** QA returns math over hardcoded defaults (`94.6 PASSED`) without scanning files; Handover emits `.zip` URLs without generating any archive.
12. **Pytest `conftest.py` Incompatible with `pytest-asyncio 1.4.0`:** Defines deprecated session `event_loop` fixture alongside `SharedMockAsyncSession`, while `asyncio.ProactorEventLoop()` hangs inside restricted Windows sandboxes and hides real PostgreSQL failures.
13. **Deployment & Compose Desync ([Dockerfile](file:///D:/YDB/Projects/YBD%201Business/Dockerfile), [docker-compose.yml](file:///D:/YDB/Projects/YBD%201Business/docker-compose.yml), [deployment.sh](file:///D:/YDB/Projects/YBD%201Business/deployment/deployment.sh)):** Wrong FastAPI module in `Dockerfile` (`main:app` vs `/healthz` probe), `JWT_SECRET` vs `SECRET_KEY` env mismatch, missing `frontend`/`nginx` containers, and missing SQL migration step before seeding.

---

## 3. Documented vs. Missing Features Gap Summary

| Documented Feature | Reality in Codebase |
| :--- | :--- |
| "218 DB tables across 18 groups" | **73 tables** across 22 SQL migrations; only **39** have ORM models; **34** completely unused in app code |
| "19 Departments / ~220 Logical AI Roles" | **3 agent files** (2 broken on construction) + **5 prompt markdown files** |
| "Redis 7 Queues (`Q1`–`Q7`) & Event Bus" | **Zero `redis` imports**; two redundant in-memory `asyncio.Queue` dicts |
| "n8n Workflow Orchestration" | **0% implemented** (zero references) |
| "Supabase Auth/DB/Storage & Cloudinary / Cloudflare R2" | **0% implemented** (local JSON identity store + local disk storage) |
| "Multi-Model AI Router (OpenAI, Claude, Gemini, Groq, OpenRouter)" | **Ollama-only** provider class (`httpx` to `localhost:11434`); others have config keys only |
| "17 Live Marketplace Scrapers" | **12 return static mock lists**; 1 hits fake `agency-client.com`; 1 references dead StackOverflow Jobs RSS |
| "28 Frontend Pages & Live Dashboards" | **25 `page.tsx` routes** (`approvals`, `crm` are re-export wrappers; `ai-ops`, `analytics`, `execution`, `proposals`, `proposal` use static/simulated state; `dashboard` actions don't call backend) |

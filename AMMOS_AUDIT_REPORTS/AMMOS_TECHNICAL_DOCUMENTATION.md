# AMMOS — Verified Technical Documentation

**Repository Root:** `D:/YDB/Projects/YBD 1Business`  
**Audit Snapshot:** 2026-12-03 (reflects exact verified files, symbols, counts, and schemas)

---

## 1. Repository Layout & Inventory

| Directory / File | Verified Purpose & Actual Contents |
| :--- | :--- |
| [backend/](file:///D:/YDB/Projects/YBD%201Business/backend/app.py) | Python FastAPI backend (~20+ packages: `api`, `core`, `models`, `services`, `middleware`, `permissions`, `events`, `execution`, `marketplace`, `opportunity`, `requirement`, `proposal`, `revops`, `acquisition`, `delivery`, `ceo`, `capability`, `kare`, `integrations`). |
| [agents/](file:///D:/YDB/Projects/YBD%201Business/agents/base_agent.py) | `base_agent.py`, `memory_manager.py`, `prompt_loader.py`, plus 3 agent files: `agency/execution_agent.py`, `executive/ceo_director.py`, `research/research_director.py`. |
| [prompts/](file:///D:/YDB/Projects/YBD%201Business/prompts/system/master_system_prompt.md) | 5 Markdown prompt files: `system/master_system_prompt.md`, `research/market_research_prompt.md`, `agency/{client_comm,proposal_generation,requirement_analysis}_prompt.md`. |
| [database/](file:///D:/YDB/Projects/YBD%201Business/database/seeds/seed_data.py) | 22 SQL migrations (`00001`–`00022`) in `database/migrations/versions/` + `seeds/seed_data.py`. |
| [frontend/](file:///D:/YDB/Projects/YBD%201Business/frontend/package.json) | Next.js 14.1.0 / React 18.2.0 App Router (`25` `page.tsx` routes, `17` components in `frontend/components/`, `AuthContext.tsx`, `services/api.ts`, `utils/apiHost.ts`). |
| [deployment/](file:///D:/YDB/Projects/YBD%201Business/deployment/docker-compose.prod.yml) | `docker-compose.prod.yml`, `nginx.conf`, `production.env.example`, `deployment.sh`, `deployment.ps1`. Root also has `Dockerfile`, `docker-compose.yml`, `START_AMMOS.bat`, `START_REMOTE_TUNNEL.bat`. |
| [scripts/](file:///D:/YDB/Projects/YBD%201Business/scripts/start.py) | 59 operational, launcher, demo, and validation scripts (`start.py`, `bootstrap_supervisor.py`, `repo_audit_tool.py`, `security_audit.py`, etc.). |
| [tests/](file:///D:/YDB/Projects/YBD%201Business/tests/conftest.py) | 38 `test_*.py` files totaling **192 collected tests** (`85` sync, `107` async) across `unit/`, `integration/`, `security/`, `ai/`, `e2e/`, `workflow/`, `performance/`. |
| [storage/](file:///D:/YDB/Projects/YBD%201Business/storage/) | Local runtime artifact folders, `identity_store.json`, `backups/*.sql`. |
| *(Missing Top-Level Folders)* | `workflows/`, `integrations/`, `analytics/`, `monitoring/`, `infrastructure/`, `configs/`, `tools/` (listed in `README.md` but absent on disk). |

---

## 2. Verified Database Structure (73 SQL Tables / 39 ORM Models)

### ORM-Mapped Tables (`00001`–`00017`, `39` tables in `backend/models/`)
- **[identity.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/identity.py) (`00001`, 8 tables):** `users`, `roles`, `permissions`, `user_roles`, `role_permissions`, `sessions`, `api_keys`, `user_metadata`
- **[organization.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/organization.py) (`00002`, 5 tables):** `organizations`, `departments`, `teams`, `user_organizations`, `department_members`
- **[configuration.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/configuration.py) (`00003`, 4 tables):** `system_configs`, `department_configs`, `feature_flags`, `integration_configs`
- **[workflow.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/workflow.py) (`00004`, 5 tables):** `workflows`, `workflow_steps`, `workflow_tasks`, `workflow_queues`, `workflow_logs`
- **[research.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/research.py) (`00005`, 5 tables):** `research_requests`, `market_research`, `competitor_intelligence`, `keyword_research`, `opportunity_scores`
- **[opportunity.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/opportunity.py) (`00006`–`00017`, 12 tables):** `agency_opportunities`, `agency_requirement_analyses`, `agency_proposals`, `agency_deliverables`, `agency_quality_reviews`, `agency_human_approvals`, `agency_upload_packages`, `agency_client_communications`, `agency_portfolio_items`, `agency_learning_logs`, `agency_growth_suggestions`, `agency_capability_evaluations`

### SQL-Only Tables Without ORM Models (`00018`–`00022`, `34` tables)
- **`00018_revops_enterprise_core.sql` (7):** `clients`, `client_timelines`, `followup_tasks`, `maintenance_contracts`, `upsell_signals`, `negotiation_history`, `business_decisions`
- **`00019_client_acquisition_intelligence.sql` (7):** `market_intelligence_reports`, `client_psychology_profiles`, `opportunity_scores_v2`, `competitor_pricing_analyses`, `outreach_strategies`, `win_predictions`, `acquisition_learning_logs`
- **`00020_autonomous_delivery_intelligence.sql` (8):** `delivery_projects`, `work_packages`, `qa_audits`, `handover_packages`, `change_requests`, `delivery_bugs`, `deployment_specs`, `delivery_learning_logs`
- **`00021_ceo_intelligence_business_os.sql` (10):** `executive_morning_briefs`, `business_knowledge_nodes`, `business_knowledge_edges`, `financial_ledger_entries`, `company_health_audits`, `business_analytics_snapshots`, `prediction_models`, `strategic_ceo_decisions`, `automation_command_logs`, `learning_intelligence_insights`
- **`00022_pgvector_memory.sql` (2):** `vector_memories`, `ai_token_cost_ledger`

---

## 3. FastAPI API Inventory (`backend.app:app` — 185 Route Objects)

| Prefix / Router | Source File | Route Count | Auth Guarded? |
| :--- | :--- | :---: | :--- |
| `/openapi.json`, `/docs`, `/docs/oauth2-redirect`, `/redoc` | FastAPI built-in | 4 | Public |
| `/healthz`, `/ready`, `/healthz/wave1..6` | [backend/health.py](file:///D:/YDB/Projects/YBD%201Business/backend/health.py) | 8 | Public |
| `/api/v1/auth/*` | [auth.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/auth.py) | 11 | Mixed (`me`, `profile`, `change-password`, `users*` guarded; `/setup` open; `/verify-pin` open) |
| `/api/v1/settings/*` | [settings_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/settings_api.py) | 3 | `GET /system` & `PUT /system` (`CEO` JWT); `GET /secrets` (hardcoded `X-CEO-PIN` header) |
| `/api/v1/subscriptions*` | [subscriptions.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/subscriptions.py) | 3 | **None** |
| `/api/v1/storage/*` | [storage_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/storage_api.py) | 4 | **None** (trusts body `role`) |
| `/api/v1/repository/health` | [repository_health_api.py](file:///D:/YDB/Projects/YDB%201Business/backend/api/v1/repository_health_api.py) | 1 | **None** |
| `/api/v1/billing/*`, `/api/v1/webhooks/stripe` | [billing_api.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/billing_api.py), [webhooks.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/webhooks.py) | 3 | **None** (webhook uses flawed `verify_and_construct_event`) |
| `/api/v1/ws/execution/{task_id}` & `/api/v1/api/v1/ws/execution/{task_id}` | [router.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/router.py), [websocket.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/websocket.py) | 2 | JWT query param token (`authenticate_ws_connection`); root path missing in `app.py` |
| `/api/v1/research/*` | [research.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/research.py) | 2 | `require_permissions` |
| `/api/v1/agency/*` (opportunities, requirements, proposals, execution, quality, approvals, upload_assistant, communication, portfolio, learning, growth, cde) | `backend/api/v1/*.py` (12 controllers) | 26 | `require_permissions` |
| `/api/v1/telegram/*` | [telegram_webhook.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/telegram_webhook.py) | 3 | **None** |
| `/api/v2/opportunities/*` | [backend/opportunity/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/api.py) | 9 | **None** |
| `/api/v3/requirements/*` | [backend/requirement/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/requirement/api.py) | 7 | **None** |
| `/api/v4/proposals/*` | [backend/proposal/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/proposal/api.py) | 10 | **None** |
| `/api/v5/executions/*` | [backend/execution/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/execution/api.py) | 11 | **None** |
| `/api/v6/marketplace/*` | [backend/marketplace/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/api.py) | 13 | **None** |
| `/api/v1/revops/*` | [backend/revops/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/revops/api.py) | 21 | **None** |
| `/api/v1/acquisition/*` | [backend/acquisition/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/acquisition/api.py) | 11 | **None** |
| `/api/v1/delivery/*` | [backend/delivery/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/delivery/api.py) | 10 | **None** |
| `/api/v1/ceo/*` | [backend/ceo/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/ceo/api.py) | 10 | **None** |
| `/api/v2/capability/*` | [backend/capability/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/capability/api.py) | 7 | **None** |
| `/api/v2/kare/*` | [backend/kare/api.py](file:///D:/YDB/Projects/YBD%201Business/backend/kare/api.py) | 6 | **None** |

---

## 4. Frontend Application Inventory (`25` App Router Pages)

Routes in `frontend/app/`:
`/`, `/acquisition`, `/ai-ops`, `/analytics`, `/approvals` *(wrapper -> `/notifications`)*, `/capabilities`, `/ceo-command`, `/crm` *(wrapper -> `/revops`)*, `/dashboard`, `/delivery`, `/execution`, `/knowledge-reuse`, `/login`, `/marketplace`, `/notifications`, `/proposal`, `/proposals`, `/repository-health`, `/revenue`, `/revops`, `/settings`, `/setup`, `/storage`, `/subscriptions`, `/timeline`.

---

## 5. Test Suite Inventory (`192` Collected Tests)

- **Synchronous Unit & Security Tests (`85` total; `84` executed & passed, `1` skipped/blocked on `TestClient` AnyIO loop):**
  - `test_rbac.py` (`2`), `test_acquisition_engine.py` (`9`), `test_capability_intelligence_engine.py` (`6`), `test_ceo_engine.py` (`10`), `test_delivery_engine.py` (`10`), `test_growth_service.py` (`1`), `test_kare_engine.py` (`6`), `test_revops_engine.py` (`9`), `test_services.py` (`3`), `test_universal_decision_engine.py` (`8`), `test_prompt_loader.py::test_prompt_loader_import` (`1`), `test_docker_execution.py` (`6` sync of `7`), `test_playwright_scraping.py` (`4` sync of `7`), `test_vector_memory.py` (`6` sync of `9`), `test_websocket_execution.py` (`3` of `4` sync; `TestClient` test blocked by sandbox loop).
- **Async Tests (`107` `async def` tests across 25 files):** All blocked in the Windows networkless sandbox due to `asyncio.ProactorEventLoop()` initialization hang; additionally rely on `tests/conftest.py` `SharedMockAsyncSession` rather than PostgreSQL.

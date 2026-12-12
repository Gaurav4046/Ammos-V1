# AMMOS V1 — API Documentation

**Canonical App:** `backend.app:app` (`backend.main:app`)  
**Auth Scheme:** `Authorization: Bearer <JWT>` (`HS256`, role normalized across `CEO`, `ADMIN`/`ADMINISTRATOR`, `MANAGER`/`DEPARTMENT_DIRECTOR`, `EMPLOYEE`/`AI_AGENT`, `VIEWER`)

---

## 1. Public Health, Bootstrap & Webhook Endpoints

| Method & Path | Auth / Verification | Purpose |
| :--- | :--- | :--- |
| `GET /health`, `/healthz`, `/ready` | Public | Liveness & readiness probes returning status and `correlation_id` |
| `GET /healthz/wave1..6` | Public | Subsystem health checks (`wave1`..`wave6`) |
| `GET /api/v1/auth/setup-status` | Public | Check whether initial CEO bootstrap has completed |
| `POST /api/v1/auth/setup` | Locked once initialized (`403`); optional `SETUP_BOOTSTRAP_TOKEN` | One-time First-Run CEO account bootstrap |
| `POST /api/v1/auth/login` | Public (PBKDF2-HMAC-SHA256 verification) | Authenticate and issue Bearer JWT |
| `POST /api/v1/webhooks/stripe` | Cryptographic `Stripe-Signature` HMAC-SHA256 (`stripe.WebhookSignature.verify_header`) | Process `checkout.session.completed` idempotently |
| `POST /api/v1/telegram/webhook` | Mandatory `X-Telegram-Bot-Api-Secret-Token` (`hmac.compare_digest`) | Receive Telegram inline approval callbacks |

---

## 2. Protected Identity, Settings & Operations (`/api/v1/*`)

- `GET /api/v1/auth/me`, `POST /api/v1/auth/profile`, `POST /api/v1/auth/change-password`, `POST /api/v1/auth/logout` — Authenticated user context
- `POST /api/v1/auth/verify-pin` — Authenticated `CEO` step-up password verification
- `GET /api/v1/auth/users`, `POST /api/v1/auth/users/create`, `POST /api/v1/auth/users/status` — `CEO` / `ADMIN` user management
- `GET /api/v1/settings/system`, `PUT /api/v1/settings/system`, `GET /api/v1/settings/secrets` — `CEO` role + step-up PBKDF2 `X-CEO-PIN` verification on updates; strictly masked key presence (`NOT_CONFIGURED` vs masked prefix)
- `GET /api/v1/storage/metrics`, `GET /classification`, `POST /owner-decision`, `POST /cleanup` — JWT + RBAC (`SECURITY_AUDIT` / `EXEC_OVERRIDE`), role derived strictly from JWT claims
- `GET /api/v1/subscriptions`, `GET /summary`, `POST ""` — `PermissionCode.FINANCE_READ`
- `GET /api/v1/repository/health` — `PermissionCode.SECURITY_AUDIT`
- `POST /api/v1/billing/checkout-session`, `GET /status` — `get_current_user_context`
- `POST /api/v1/telegram/send_card`, `POST /test-alert` — `PermissionCode.APPROVAL_DECIDE`
- `WS /ws/execution/{task_id}`, `WS /api/v1/ws/execution/{task_id}` — JWT query/header auth + role authorization (`authenticate_ws_connection`, `authorize_ws_task_access`)

---

## 3. Core V1 Opportunity Intelligence Engine (`/api/v1/v1-opportunity/*`)

| Endpoint | Permission | Description |
| :--- | :--- | :--- |
| `POST /api/v1/v1-opportunity/discover` | `research:submit` | Discover & normalize opportunities from approved sources (`remoteok`, `reddit`, `rss_feed`) respecting `robots.txt` & politeness delays |
| `POST /api/v1/v1-opportunity/evaluate` | `research:submit` | Run Ollama AI extraction, historical feedback calibration, configurable weighted scoring (`25/20/20/15/10/10`), hard-rejection checks, and persist `OpportunityDecisionLog` |
| `GET /api/v1/v1-opportunity/evaluations` | `research:read` | List persisted evaluations, score breakdowns, AI analysis, and outcomes |
| `GET /api/v1/v1-opportunity/weights` | `research:read` | Fetch active scoring weights & thresholds |
| `PUT /api/v1/v1-opportunity/weights` | `admin:manage_users` | Update scoring weights (must sum to `1.0`) & thresholds |
| `POST /api/v1/v1-opportunity/{opportunity_id}/feedback` | `approval:decide` | Record human decision, `actual_effort_hours`, `actual_profit_usd`, and `outcome_status` |

---

## 4. Core V1 Multi-Agent Execution (`/api/v1/agents/*`)

| Endpoint | Permission | Description |
| :--- | :--- | :--- |
| `GET /api/v1/agents/registry` | `workflow:read` | List all 8 registered V1 agents & capabilities |
| `POST /api/v1/agents/pipeline/run` | `workflow:trigger` | Run Stages 3–8 (`Requirement` -> `Planning` -> `Dev` -> `Testing` -> `QA` -> `Delivery` ZIP) gated on `human_approved_opportunity` & `human_approved_delivery` |
| `GET /api/v1/agents/executions/{workflow_run_id}` | `workflow:read` | Retrieve persisted per-stage `AgentExecutionRecord` audit trail |

---

## 5. Protected Domain Routers (`backend/*/api.py`)

All 11 domain routers mounted on `backend.app:app` enforce JWT authentication + Level 7 RBAC:
- `/api/v2/opportunities/*` (`research:read`), `/api/v3/requirements/*` (`research:read`), `/api/v4/proposals/*` (`product:read`), `/api/v5/executions/*` (`workflow:read`), `/api/v6/marketplace/*` (`research:read`)
- `/api/v1/revops/*` (`finance:read`), `/api/v1/acquisition/*` (`research:read`), `/api/v1/delivery/*` (`product:read`), `/api/v1/ceo/*` (`exec:read`), `/api/v2/capability/*` (`JWT`), `/api/v2/kare/*` (`JWT`).

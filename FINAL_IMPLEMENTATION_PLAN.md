# AMMOS — FINAL IMPLEMENTATION PLAN & DESIGN FREEZE

**System**: AI Revenue Operating System (AMMOS)  
**Workspace**: `D:\YDB\Projects\YBD 1Business`  
**Branch**: `feature/v2.0-revenue-os`  
**Status**: **FROZEN ROADMAP — NO FUTURE REDESIGNS**  
**Goal**: Elevate AMMOS from functional baseline to 100% production-ready enterprise deployment.

---

## 1. Architectural Philosophy & Freeze Directives

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      AMMOS FINAL DESIGN FREEZE                          │
├─────────────────────────────────────────────────────────────────────────┤
│ 1. NO MORE WAVES         : All future work fits within this 5-Phase Plan│
│ 2. NO ARCHITECTURE CHANGES: Domain structure (backend/*) is locked      │
│ 3. NO SCHEMATIC SHIFTS  : Core database schemas (00001-00017) are locked│
│ 4. PRODUCTION FOCUS     : Real APIs, Real Billing, Real Sandboxing      │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Definitive 5-Phase Execution Roadmap

```
Phase 1: Core Hardening & Quality Gate Freeze
   │
   ▼
Phase 2: Live Marketplace & Anti-Bot Engine
   │
   ▼
Phase 3: Real CRM Sync & Stripe Financial Webhooks
   │
   ▼
Phase 4: Sandboxed Docker Execution & Git Push
   │
   ▼
Phase 5: Real-Time WebSockets Portal & Final Verification
```

---

### Phase 1: Core Hardening & Quality Gate Freeze
**Objective**: Fix test suite deprecations, consolidate API endpoints, and initialize vector memory.

1. **Fix E2E Test Suite (`tests/e2e/test_end_to_end.py`)**:
   - Update HTTPX AsyncClient syntax from `AsyncClient(app=app)` to `AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`.
   - Inject SQLite fallback DB session fixture for isolated offline E2E test execution.
   - Achieve 100% green test suite execution (88/88 passing tests).
2. **Consolidate API Endpoint Routing**:
   - Deprecate duplicate routes in `backend/api/v1/` by forwarding requests directly to domain routers (`backend/opportunity/api.py`, `backend/requirement/api.py`, etc.).
3. **Initialize PgVector Memory Extension**:
   - Add DB migration `00018_pgvector_memory.sql` to activate vector embeddings for semantic document search in `backend/core/memory_layer.py`.

---

### Phase 2: Live Marketplace Scraping & Anti-Bot Infrastructure
**Objective**: Transition marketplace connectors from fallback mocks to live, resilient scraping.

1. **Headless Playwright Scraping Engine**:
   - Implement Playwright browser scraper service inside `backend/marketplace/engines.py` to parse live job postings from Upwork, Fiverr, and Freelancer.
2. **Proxy Rotation & Anti-Bot Shield**:
   - Integrate proxy rotation middleware in `backend/marketplace/connectors/base.py` to bypass Cloudflare rate-limits and Captchas.
3. **Automated Lead Ingestion Pipeline**:
   - Connect live job intake directly into `backend/opportunity/manager.py` for real-time opportunity scoring.

---

### Phase 3: Real CRM Sync & Stripe Financial Webhooks
**Objective**: Connect AMMOS to live client CRMs and enable automated revenue collection.

1. **HubSpot & Salesforce Bi-Directional Sync**:
   - Implement OAuth2 sync in `backend/revops/crm.py` to push leads, deals, and AI proposal documents into client CRMs.
2. **Stripe Billing & Checkout Webhooks**:
   - Implement Stripe Checkout session generator in `backend/proposal/pricing.py`.
   - Add `/api/v1/webhooks/stripe` route to automatically mark proposals as `PAID` upon receiving `checkout.session.completed` events.

---

### Phase 4: Sandboxed Docker Execution & Automated Git Push
**Objective**: Transform code generation into an isolated, enterprise-grade delivery pipeline.

1. **Ephemeral Sandboxed Docker Runner**:
   - Refactor `backend/execution/executor.py` to run agent generated code inside isolated, ephemeral Docker containers with CPU/RAM resource limits.
2. **Automated Client Git Delivery**:
   - Implement automatic `git init`, `git commit`, and `git push` runner to deliver finished code packages directly to client GitHub/GitLab repositories.

---

### Phase 5: Real-Time WebSockets Client Portal & Final Verification
**Objective**: Provide live streaming visibility to human operators and conduct final acceptance.

1. **FastAPI WebSockets Gateway**:
   - Add `/ws/execution/{task_id}` WebSocket route emitting real-time agent output logs, memory updates, and metrics.
2. **Next.js Real-Time UI Integration**:
   - Update `frontend/services/api.ts` to consume WebSockets streams and render live agent activity feeds in `frontend/app/ai-ops/page.tsx`.
3. **Final System Acceptance Run**:
   - Execute `scripts/system_acceptance_test.py` and freeze the production release.

---

## 3. Verification & Acceptance Criteria

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     FINAL ACCEPTANCE CHECKLIST                          │
├─────────────────────────────────────────────────────────────────────────┤
│ [ ] All 88 Pytest tests passing cleanly (100% Green)                   │
│ [ ] PgVector enabled and storing semantic memory embeddings             │
│ [ ] Upwork/Fiverr scrapers operating via Playwright headless engine     │
│ [ ] Stripe Webhook receiving test payments and marking deals PAID        │
│ [ ] Code execution running inside isolated Docker sandboxes             │
│ [ ] Next.js dashboard streaming agent logs via WebSockets               │
│ [ ] Zero code changes required after Phase 5 completion                 │
└─────────────────────────────────────────────────────────────────────────┘
```

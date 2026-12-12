# AMMOS Final Project Manifest — Phase 2.75

**Cleanup Date:** August 8, 2026  
**Version:** 2.75 Enterprise Final  
**Platform Status:** PRODUCTION READY (20/20 E2E Workflows Verified, 158/158 Pytest Passed)

---

## 1. Core Source Code Architecture

| Component | Path / Location | Status | Description |
| :--- | :--- | :--- | :--- |
| **Backend App Factory** | `backend/app.py` | `PROTECTED` | FastAPI master application factory & middleware routing |
| **Identity Service** | `backend/services/identity_service.py` | `PROTECTED` | First setup wizard, PBKDF2/bcrypt hashing, RBAC |
| **Storage Manager** | `backend/services/storage_manager.py` | `PROTECTED` | Provider-agnostic storage layer, retention, 15 GB target |
| **Storage API Router** | `backend/api/v1/storage_api.py` | `PROTECTED` | Endpoints for storage metrics, classification, cleanup |
| **Repo Health API** | `backend/api/v1/repository_health_api.py` | `PROTECTED` | Real-time static analysis & health score API |
| **Capability Engine (CDE)**| `backend/api/v1/capability_engine.py` | `PROTECTED` | Capability Decision Engine API controller |
| **Frontend Root** | `frontend/app/` | `PROTECTED` | Next.js 14 App Router enterprise frontend interface |
| **Repository Health UI** | `frontend/app/repository-health/page.tsx` | `PROTECTED` | Repository Health % & duplication intelligence UI |
| **Storage Monitor UI** | `frontend/app/storage/page.tsx` | `PROTECTED` | Storage classification & 15 GB free plan monitor UI |

---

## 2. Authoritative Reports & Documentation

| Category | Authoritative File | Version Family Status |
| :--- | :--- | :--- |
| **Phase 2.75 Final Report** | `ENTERPRISE_CLEANUP_AND_STORAGE_REPORT.md` | `AUTHORITATIVE (Latest)` |
| **Project Manifest** | `FINAL_PROJECT_MANIFEST.md` | `AUTHORITATIVE` |
| **Enterprise Audit** | `ENTERPRISE_AUDIT_REPORT.md` | `AUTHORITATIVE` |
| **Validation Report** | `ENTERPRISE_VALIDATION_REPORT.md` | `AUTHORITATIVE` |
| **System Scorecard** | `SYSTEM_SCORECARD_FINAL.md` | `AUTHORITATIVE` |
| **Phase 2 Production** | `HYBRID_PHASE_2_PRODUCTION_FINALIZATION_REPORT.md` | `AUTHORITATIVE` |
| **Data Reset Log** | `PRODUCTION_DATA_RESET_REPORT.md` | `HISTORICAL RECORD` |

---

## 3. Critical Configuration & Security Files

| File | Purpose | Retention |
| :--- | :--- | :--- |
| `.env` | Active environment configuration & JWT secrets | `CRITICAL (DO NOT DELETE)` |
| `.env.example` | Template environment schema | `PROTECTED` |
| `backend/config.py` | Typed Pydantic system settings | `CRITICAL (DO NOT DELETE)` |
| `storage/identity_store.json` | CEO account & PBKDF2 hash identity store | `CRITICAL (DO NOT DELETE)` |
| `requirements.txt` | Backend Python dependencies | `PROTECTED` |
| `Dockerfile` | Container runtime image specification | `PROTECTED` |
| `docker-compose.yml` | Multi-container orchestration spec | `PROTECTED` |

---

## 4. Protected vs Cleanup Candidate Classification

- **CRITICAL / PROTECTED (2,450 Files)**: Core application logic, database schemas, active routes, configuration files.
- **OWNER_ONLY (69 Files)**: Executive briefing documents, financial models, strategy reports.
- **SUPERSEDED / CLEANUP CANDIDATES (0 Active Duplicates)**: SHA-256 hash comparison verified zero duplicate source files.
- **TEMPORARY DATA**: Safe build caches in `.next/` and `.pytest_cache/` automatically managed by retention policies.

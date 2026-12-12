# AMMOS V1 — Database Documentation

**ORM:** SQLAlchemy `2.0.28` (`sqlalchemy.Uuid` portable across PostgreSQL `asyncpg` and SQLite `aiosqlite`)  
**Total Schema:** **76 Tables** (`23` SQL migration files in `database/migrations/versions/00001`..`00023` + `76` matching ORM models in `backend/models/`)  
**Migration Tooling:** [alembic.ini](file:///D:/YDB/Projects/YBD%201Business/alembic.ini), [database/alembic/env.py](file:///D:/YDB/Projects/YBD%201Business/database/alembic/env.py), [database/migrate.py](file:///D:/YDB/Projects/YBD%201Business/database/migrate.py)

---

## 1. Complete Table Inventory by Module Group (`76 / 76` ORM Coverage)

| Migration File(s) | ORM Module | Tables Included | Count |
| :--- | :--- | :--- | :---: |
| `00001` | [identity.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/identity.py) | `users`, `roles`, `permissions`, `user_roles`, `role_permissions`, `sessions`, `api_keys`, `user_metadata` | 8 |
| `00002` | [organization.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/organization.py) | `organizations`, `departments`, `teams`, `user_organizations`, `department_members` | 5 |
| `00003` | [configuration.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/configuration.py) | `system_configs`, `department_configs`, `feature_flags`, `integration_configs` | 4 |
| `00004` | [workflow.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/workflow.py) | `workflows`, `workflow_steps`, `workflow_tasks`, `workflow_queues`, `workflow_logs` | 5 |
| `00005` | [research.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/research.py) | `research_requests`, `market_research`, `competitor_intelligence`, `keyword_research`, `opportunity_scores` | 5 |
| `00006`–`00017` | [opportunity.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/opportunity.py) | `agency_opportunities`, `agency_requirement_analyses`, `agency_proposals`, `agency_deliverables`, `agency_quality_reviews`, `agency_human_approvals`, `agency_upload_packages`, `agency_client_communications`, `agency_portfolio_items`, `agency_learning_logs`, `agency_growth_suggestions`, `agency_capability_evaluations` | 12 |
| `00018` | [revops.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/revops.py) | `clients`, `client_timelines`, `followup_tasks`, `maintenance_contracts`, `upsell_signals`, `negotiation_history`, `business_decisions` | 7 |
| `00019` | [acquisition.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/acquisition.py) | `market_intelligence_reports`, `client_psychology_profiles`, `opportunity_scores_v2`, `competitor_pricing_analyses`, `outreach_strategies`, `win_predictions`, `acquisition_learning_logs` | 7 |
| `00020` | [delivery.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/delivery.py) | `delivery_projects`, `work_packages`, `qa_audits`, `handover_packages`, `change_requests`, `delivery_bugs`, `deployment_specs`, `delivery_learning_logs` | 8 |
| `00021` | [ceo.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/ceo.py) | `executive_morning_briefs`, `business_knowledge_nodes`, `business_knowledge_edges`, `financial_ledger_entries`, `company_health_audits`, `business_analytics_snapshots`, `prediction_models`, `strategic_ceo_decisions`, `automation_command_logs`, `learning_intelligence_insights` | 10 |
| `00022` | [vector_memory.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/vector_memory.py) | `vector_memories`, `ai_token_cost_ledger` | 2 |
| `00023` | [v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/v1_engine.py) | `opportunity_scoring_configs`, `opportunity_decision_logs`, `agent_execution_records` | 3 |
| **Total** | **12 ORM Modules** | **All 76 Tables Mapped & Registered in `Base.metadata`** | **76** |

---

## 2. Database Session, Transactions & Verification

- [backend/database.py](file:///D:/YDB/Projects/YBD%201Business/backend/database.py): `get_db()` manages async session scope with automatic `commit()` on success and `rollback()` on exception; [backend/dependencies.py](file:///D:/YDB/Projects/YBD%201Business/backend/dependencies.py) `get_db_session()` now delegates to `get_db()` instead of yielding `None`.
- **Clean-DB Verification:** Executed `run_clean_migrations()` in `tests/e2e/test_v1_end_to_end.py` against a clean `sqlite+aiosqlite` database: `orm_table_count == 76` and `verified_db_table_count == 76`.
- **PostgreSQL Runtime Note:** PostgreSQL (`5432`) and Docker Desktop were offline on the host during this session; when Docker/PostgreSQL is started, run `python -m database.migrate` (or `alembic upgrade head`) against `DATABASE_URL=postgresql+asyncpg://...`.

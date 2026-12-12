# AMMOS V1 — Multi-Agent System Documentation

**Core Orchestrator:** [backend/core/v1_agents.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/v1_agents.py) (`V1MultiAgentOrchestrator`)  
**Base Runtime:** [agents/base_agent.py](file:///D:/YDB/Projects/YBD%201Business/agents/base_agent.py) (`BaseAgent`, `AgentMetadata`, `ExecutionTelemetry`)  
**Registry & Bus:** [backend/core/agent_registry.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/agent_registry.py), [backend/core/event_bus.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/event_bus.py)

---

## 1. Registered V1 Agents (8 Required Agents)

| Stage | Agent ID | Role | Department | Human Gate / Verification Behavior |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `v1_opportunity_discovery` | Opportunity Discovery Agent | `DEPT_02_RESEARCH` | Fetches from approved sources (`remoteok`, `reddit`, `rss_feed`) respecting `robots.txt` |
| **2** | `v1_opportunity_evaluation` | Opportunity Evaluation Agent | `DEPT_02_RESEARCH` | Ollama extraction + weighted scoring + hard-rejection rules (**stops at Gate 1**) |
| **3** | `v1_requirement_analysis` | Requirement Analysis Agent | `DEPT_03_AGENCY` | Requires `human_approved_opportunity=True`; produces functional & acceptance specs |
| **4** | `v1_planning` | Planning Agent | `DEPT_03_AGENCY` | Synthesizes WBS tasks with effort estimates |
| **5** | `v1_development` | Development Agent | `DEPT_04_ENGINEERING` | Generates solution notes + Python deliverable & unit test files |
| **6** | `v1_testing` | Testing Agent | `DEPT_05_QA` | Runs `py_compile` + functional assertions against generated deliverable code |
| **7** | `v1_quality_assurance` | Quality Assurance Agent | `DEPT_05_QA` | Runs Python `ast` security scan + QA threshold check (`>= 75.0`) |
| **8** | `v1_delivery` | Delivery Agent | `DEPT_06_DELIVERY` | Builds real ZIP archive (`deliverable.py`, `test_deliverable.py`, `README.md`) via `storage_provider`; **Gate 2** (`human_approved_delivery`) controls `RELEASED_APPROVED` vs pending release |

---

## 2. Legacy Director Fixes & Reliability Mechanisms

- Fixed [agents/executive/ceo_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/executive/ceo_director.py) and [agents/research/research_director.py](file:///D:/YDB/Projects/YBD%201Business/agents/research/research_director.py) to supply required `prompt_id` and remove invalid `system_prompt` field on `AgentMetadata`.
- Added retry wrapper (`_run_with_retry`, `max_retries=2`), `EventBus` inter-stage messaging (`AGENT_STAGE_COMPLETED`), and SQL persistence to `agent_execution_records`.
- Local AI provider uses Ollama (`qwen2.5:7b` at `http://localhost:11434`, `keep_alive: "10m"`). Live JSON response verified in `15.11s` on host CPU; deterministic fallback activates cleanly on `ReadTimeout` or offline Ollama without fabricating LLM completion flags (`ai_driver` explicitly marks `"ollama_live"` vs fallback).

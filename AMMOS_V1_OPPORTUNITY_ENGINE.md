# AMMOS V1 — Opportunity Intelligence Engine Documentation

**Core Implementation:** [backend/opportunity/v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/opportunity/v1_engine.py)  
**API Controller:** [backend/api/v1/v1_opportunity.py](file:///D:/YDB/Projects/YBD%201Business/backend/api/v1/v1_opportunity.py)  
**ORM Tables:** `opportunity_scoring_configs`, `opportunity_decision_logs` ([v1_engine.py](file:///D:/YDB/Projects/YBD%201Business/backend/models/v1_engine.py))

---

## 1. End-to-End Pipeline Capabilities (Phase 5 A–F)

- **A. Policy-Respecting Discovery (`discover_from_approved_sources`):** Aggregates approved public connectors (`remoteok`, `reddit`, `rss_feed`), enforces `robots.txt` checks via `check_robots_policy()`, and applies `anti_bot_engine` per-domain concurrency/rate limits. Dead `stackoverflow.com/jobs/feed` was replaced in [rss_feed.py](file:///D:/YDB/Projects/YBD%201Business/backend/marketplace/connectors/rss_feed.py) with `weworkremotely.com/remote-jobs.rss`.
- **B. Standardization (`V1NormalizedOpportunity`):** Normalizes `opportunity_id`, `title`, `source`, `client_info`, `description`, `required_skills`, `budget_usd`, `deadline`, `estimated_effort_hours`, `competition_info`, `source_url`, `category`, `compliance_flagged`, and `discovery_timestamp`.
- **C. AI Intelligence Extraction (`extract_intelligence_with_ai`):** Prompts Ollama (`qwen2.5:7b`) for structured JSON extracting requirements, technical complexity, required capabilities, missing resources, effort hours, business value, and risks, cross-referenced with `capability_decomposer`.
- **D. Configurable Weighted Scoring (`V1ScoringWeights`):**
  - Default weights persisted in `opportunity_scoring_configs`: Technical Capability `25%`, Expected Profitability `20%`, Feasibility `20%`, Client Reliability `15%`, Time & Deadline `10%`, Strategic Business Value `10%`.
  - Administrators (`CEO`/`ADMIN`) update weights via `PUT /api/v1/v1-opportunity/weights` (strictly validated to sum to `1.0`). Every evaluation stores per-dimension scores and written evidence in `score_breakdown_json`.
- **E. Hard-Rejection Decision Engine (`ACCEPT_CANDIDATE` / `REJECT` / `MANUAL_REVIEW`):**
  - Rejects automatically before score thresholds when: security/compliance risks match (`compliance_flagged` or forbidden keywords), `expected_profit_usd <= 0` / `budget_usd <= 0`, impossible deadline (`hours_remaining < calibrated_effort * 0.5`), or all mandatory capabilities are missing.
- **F. Empirical Learning & Feedback (`get_historical_calibration` & `record_feedback`):**
  - Queries persisted `OpportunityDecisionLog` rows for the same `source` to compute empirical `effort_multiplier` (`actual_effort_hours / estimated_effort_hours`, bounded `0.5x`–`2.5x`) and `historical_approval_rate`, directly adjusting future feasibility and effort estimates.

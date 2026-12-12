# AMMOS V2 — Future Roadmap

With AMMOS V1 hardened, unified, ORM-complete (`76` tables), and end-to-end verified, the following enhancements are scoped for **Version 2.0**:

1. **Full Production PostgreSQL + `pgvector` HNSW Vector Search:**
   - Wire `VectorMemoryStore` in [backend/core/vector_memory.py](file:///D:/YDB/Projects/YBD%201Business/backend/core/vector_memory.py) directly to `vector_memories` (`pgvector`) HNSW cosine queries and `ai_token_cost_ledger` using live Ollama `/api/embeddings` (`nomic-embed-text`).
2. **External Cloud LLM Router Providers & Streaming:**
   - Implement concrete provider adapters (`OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`, `OpenRouterProvider`) behind `AIRouter` with dynamic fallback, cost tracking against `AI_DAILY_BUDGET_USD`, and SSE/WebSocket token streaming.
3. **Full Multi-Department Agent Expansion:**
   - Populate remaining department agents and Markdown prompt templates beyond the 8 V1 core agents (`Sales`, `Finance/Tax`, `Compliance`, `Marketing/Portfolio`) using `BaseAgent`.
4. **Live Containerized Code Execution & GitHub App Automation:**
   - Run dedicated DinD / rootless Docker runtime workers for Stage 5–6 code sandboxing + automated GitHub PR creation via `GitDeliveryManager`.
5. **Distributed Celery/Redis Worker Pool & External n8n Workflows:**
   - Run standalone Redis queue consumer workers decoupled from the FastAPI web process for `Q1`–`Q7` background execution, plus pre-built n8n JSON workflow templates for CRM/Slack/email sync.
6. **Frontend ESLint Enforcement & Automated Playwright UI E2E Tests:**
   - Add `.eslintrc.json` CI gate and Playwright headless browser specs covering login, setup wizard, opportunity evaluation, and approval gates.

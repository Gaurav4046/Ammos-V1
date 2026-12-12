# AI Money Machine OS (AMMOS)

## Enterprise Operating System for Automated Digital Product & Business Generation

**Brand:** Your Digital Buddy (YDB)  
**Status:** Pre-Production Implementation (Phase 1 Complete)  
**Version:** 1.0.0  

---

## 🏛️ Architectural Compliance Matrix

AI Money Machine OS is built in strict adherence to 16 Master Architectural Specification Suites:

- **PRD v2.0:** Product Requirements Document (100 FRs, 15 NFRs)
- **SDD v1.1:** System Design Document (15-Layer Decomposition, Event Bus)
- **EDA v1.0:** Enterprise Database Architecture (15 Domains, 6 Physical Layers)
- **EDSS v1.0:** Enterprise Database Schema Specifications (218 Tables, 18 Table Groups)
- **ERA v1.0:** Enterprise Relationship Architecture (Master Topology)
- **EDD v1.0:** Enterprise Data Dictionary (Global Standards & Datatypes)
- **EAAA v1.0:** Enterprise AI Agent Architecture (19 Departments, ~220 Logical Agents)
- **EAAS v1.0:** Enterprise AI Agent Specifications (18-Part Agent Schema)
- **EPA v1.0:** Enterprise Prompt Architecture (7 Categories, 10-Part Schema)
- **AWS v1.0:** Antigravity Workflow Specifications (10 Workflows, 7 Redis Queues)
- **EAPI v1.0:** Enterprise API Architecture (15 Core Microservices)
- **ESA v1.0:** Enterprise Security Architecture (10 Security Layers, Level 7 RBAC)
- **EUXA v1.0:** Enterprise UI/UX Architecture (11 Navigation Modules, 12 Control Centers)
- **ETA v1.0:** Enterprise Testing Architecture (10 Testing Pyramid Layers)
- **EDA-Deployment v1.0:** Enterprise Deployment Architecture (6 Environments)
- **EOA v1.0 & MMIG v1.0:** Enterprise Operations & Module-by-Module Implementation Blueprint

---

## 📁 Repository Directory Structure

```text
ammos/
├── backend/          # FastAPI async microservices (api, auth, services, repositories, models)
├── frontend/         # Next.js UI Control Centers (CEO Dashboard, AI Ops, Approval Center)
├── agents/           # 19 AI Department Agents (~220 Logical Roles)
├── prompts/          # System, Task, Validation & Learning Prompts
├── workflows/        # n8n Workflow DAGs & Event Orchestration
├── database/         # PostgreSQL schema migrations (218 tables), seeds, ORM models
├── integrations/     # External provider connectors (Etsy, Gumroad, Stripe, Resend, Cloudflare R2)
├── storage/          # Asset storage schemas and Cloudflare R2 wrappers
├── analytics/        # Telemetry aggregators & KPI calculations
├── monitoring/       # Health checks, alerts, and performance metrics
├── deployment/       # CI/CD workflows, Docker configs, environment setups
├── infrastructure/   # Terraform / Supabase / Redis infra manifests
├── tests/            # 10-Layer Testing Pyramid (Unit, Integration, AI QA, E2E)
├── docs/             # Master Architectural Specifications & User Guides
├── scripts/          # Database & operational utility scripts
├── configs/          # Shared runtime configuration schemas
└── tools/            # Developer tools and diagnostic utilities
```

---

## 🚀 Quick Start (Development Setup)

1. **Environment Setup:**
   ```bash
   cp .env.example .env
   ```
2. **Install Backend Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Application:**
   ```bash
   python -m backend.main
   ```
4. **Health Check:**
   Visit `http://localhost:8000/healthz` or `http://localhost:8000/ready`.

# AMMOS Capability Matrix Report

## Overview

The **Capability Availability Matrix** serves as the core mapping dictionary connecting project requirements across any domain to AMMOS operational execution paths.

---

## Capability Availability Taxonomy

Each atomic capability requirement is assigned one of 7 availability classifications:

1. `ALREADY_EXISTS`: Fully supported by existing internal AMMOS code, microservices, or active agents.
2. `AI_PERFORMABLE`: Natively executable via LLMs, Multimodal AI, or generative tools with minimal human oversight.
3. `NEEDS_HUMAN`: Requires specialized human domain expertise or manual sign-off.
4. `EXTERNAL_TOOL`: Requires third-party SaaS tool or API service.
5. `NEW_WORKFLOW_REQUIRED`: Missing capability that can be rapidly constructed (<= 2.0 hrs effort).
6. `MARKETPLACE_PURCHASE`: Acquire ready-made template or agent from AMMOS Wave 6 Marketplace.
7. `PARTNER`: Strategic partner integration required for specialized high-complexity delivery.

---

## Domain Capability Registry & Automation Benchmarks

| Domain | Capability Name | Availability | AI Automation % | Human Hrs | AI Hrs | Token Cost ($) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DESIGN** | `GRAPHIC_DESIGN` | `AI_PERFORMABLE` | 90.0% | 0.10 | 0.30 | $0.20 |
| **DESIGN** | `BRAND_IDENTITY` | `AI_PERFORMABLE` | 85.0% | 0.20 | 0.60 | $0.40 |
| **DESIGN** | `TEMPLATE_DESIGN` | `ALREADY_EXISTS` | 85.0% | 0.15 | 0.40 | $0.20 |
| **DESIGN** | `UI_UX_DESIGN` | `AI_PERFORMABLE` | 80.0% | 0.30 | 0.80 | $0.50 |
| **PROGRAMMING** | `PYTHON_CODING` | `ALREADY_EXISTS` | 85.0% | 0.20 | 0.60 | $0.30 |
| **PROGRAMMING** | `BACKEND_API` | `ALREADY_EXISTS` | 90.0% | 0.30 | 0.80 | $0.40 |
| **PROGRAMMING** | `FRONTEND_DEV` | `ALREADY_EXISTS` | 85.0% | 0.40 | 1.00 | $0.60 |
| **AUTOMATION** | `WEB_SCRAPING` | `ALREADY_EXISTS` | 90.0% | 0.15 | 0.50 | $0.20 |
| **AUTOMATION** | `WORKFLOW_AUTOMATION`| `ALREADY_EXISTS` | 85.0% | 0.20 | 0.60 | $0.30 |
| **ANALYTICS** | `BI_DASHBOARD` | `ALREADY_EXISTS` | 85.0% | 0.40 | 1.00 | $0.60 |
| **ANALYTICS** | `EXCEL_AUTOMATION` | `ALREADY_EXISTS` | 90.0% | 0.15 | 0.40 | $0.20 |
| **MARKETING** | `SEO_COPYWRITING` | `AI_PERFORMABLE` | 95.0% | 0.10 | 0.30 | $0.20 |
| **3D_GRAPHICS**| `3D_MODELING` | `NEW_WORKFLOW_REQUIRED` | 50.0% | 2.00 | 1.50 | $1.50 |
| **ARCHITECTURE**| `CAD_DRAFTING` | `PARTNER` | 30.0% | 4.00 | 1.50 | $3.00 |
| **OPERATIONS** | `CLIENT_DELIVERY_PACKAGING` | `ALREADY_EXISTS` | 95.0% | 0.05 | 0.15 | $0.05 |

---

## Dynamic Capability Expansion Engine

When a project introduces an unknown requirement:
1. `CapabilityDecomposer` dynamically creates a candidate capability entry.
2. Checks if build effort <= 2.0 hours.
3. If build effort <= 2.0 hours AND strategic reusability score >= 70.0, decision synthesizes `BUILD_NEW_CAPABILITY`.
4. Once constructed, the new workflow is stored in `CapabilityAvailabilityRegistry` for zero-cost future reusability across all client projects.

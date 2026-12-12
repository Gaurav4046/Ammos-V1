# AMMOS Capability Learning Engine Report

## Overview

The **Capability Learning Engine** (`backend/capability/learning_engine.py`) determines how AMMOS evolves its skill capabilities when confronted with low-confidence or missing technical requirements.

---

## 5 Core Decision Syntheses

1. **`LEARN`**:
   - Triggered when Learning ROI $\ge 250\%$, learning cost $\le \$300$, and market demand $\ge 60/100$.
   - Action: Develop AI execution workflow, prompt template, and code skeleton in $\le 2\text{--}3\text{ hrs}$.
2. **`BUY_TOOL`**:
   - Triggered for specialized media/software skills (e.g. Video Editing, Audio, 3D rendering) where SaaS software/API integration yields massive ROI.
   - Action: Integrate external SaaS tool API / plugin ($\$49\text{/mo}$).
3. **`PARTNER`**:
   - Triggered when market demand is low ($< 40/100$) and technical complexity is high.
   - Action: Outsource execution to verified strategic partner.
4. **`HIRE`**:
   - Triggered for high-budget enterprise contracts ($\ge \$25,000$).
   - Action: Recruit dedicated senior specialist.
5. **`IGNORE`**:
   - Triggered when ROI $< 100\%$ and competition intensity is high ($\ge 80/100$).
   - Action: Ignore oversaturated low-margin market segment.

---

## Verified Learning ROI Case Studies

| Target Skill | Confidence | Learning Cost ($) | Est. 6Mo Revenue ($) | Estimated ROI % | Synthesized Decision | Recommended Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NEXT.JS** | 90.0% | $40.00 | $15,000.00 | 37,400.0% | `LEARN` | Build AI Workflow & Prompt Skeleton |
| **VIDEO_EDITING**| 68.0% | $120.00 | $7,500.00 | 6,150.0% | `BUY_TOOL` | Acquire SaaS Tool API / Plugin ($49/mo) |
| **CAD_DRAFTING** | 30.0% | $250.00 | $1,500.00 | 500.0% | `PARTNER` | Outsource to verified strategic partner |
| **WORDPRESS_BLOG**| 40.0% | $250.00 | $400.00 | 60.0% | `IGNORE` | Ignore oversaturated low-margin market |
| **ENTERPRISE_ERP**| 50.0% | $500.00 | $30,000.00 | 5,900.0% | `HIRE` | Recruit dedicated senior specialist |

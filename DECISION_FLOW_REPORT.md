# AMMOS Universal Decision Flow Report

## Pipeline Overview

The **Universal Project Decision Engine V2** processes every incoming project opportunity through a standardized 5-Step Evaluation Pipeline:

```mermaid
flowchart TD
    A["Incoming Project Lead"] --> B["STEP 1: Feasibility Probe"]
    B --> C["STEP 2: Capability Decomposition"]
    C --> D["STEP 3: Capability Availability Check"]
    D --> E["STEP 4: Effort, Quality & Delivery Estimation"]
    E --> F["STEP 5: Commercial & Strategic CEO Analysis"]
    F --> G{"Decision Synthesis Engine"}
    
    G -->|"High Margin OR Strategic CEO Score"| H["AUTO_ACCEPT"]
    G -->|"Buildable <= 2 hrs & High Reusability"| I["BUILD_NEW_CAPABILITY"]
    G -->|"Budget >= $10k OR High Ambiguity"| J["MANUAL_REVIEW (Level-4 CEO Gate)"]
    G -->|"External Specialized Tool Needed"| K["OUTSOURCE"]
    G -->|"Enterprise Strategic Partner Needed"| L["PARTNER"]
    G -->|"Unprofitable AND Zero CEO Growth Value"| M["AUTO_REJECT"]
```

---

## Detailed Step Mechanics

### STEP 1: Feasibility Probe
- Verifies technical feasibility regardless of industry domain.
- Confirms scope parameters can be processed autonomously or semi-autonomously.

### STEP 2: Capability Decomposition
- Breaks project title, description, and required skills into atomic capability nodes (e.g. `GRAPHIC_DESIGN`, `BRAND_IDENTITY`, `CLIENT_DELIVERY_PACKAGING`).

### STEP 3: Capability Availability Check
- Maps each capability node against the Capability Availability Matrix (`ALREADY_EXISTS`, `AI_PERFORMABLE`, `NEEDS_HUMAN`, `EXTERNAL_TOOL`, `NEW_WORKFLOW_REQUIRED`, `MARKETPLACE_PURCHASE`, `PARTNER`).

### STEP 4: Effort & Quality Estimation
- **Human Effort**: Sum of expert human oversight hours.
- **AI Effort**: Sum of autonomous AI execution hours.
- **Automation %**: Weighted average AI automation percentage.
- **Internal Cost**: `(Human Hours * $35/hr) + AI Token Costs + Tool Costs`.

### STEP 5: Commercial & Strategic CEO Growth Analysis
- **Revenue**: Stated project budget.
- **Net Profit**: `Revenue - Internal Cost`.
- **Margin %**: `(Net Profit / Revenue) * 100`.
- **Composite CEO Growth Score**: Evaluates Portfolio Value (25%), Workflow Reusability (25%), Reputation (20%), Upsell Potential (15%), and Learning Value (15%).

---

## Decision Synthesis Thresholds

- **Level-4 CEO Gate**: Budget >= $10,000 USD triggers mandatory Level-4 CEO approval gate.
- **Auto Accept Threshold**:
  - `Net Profit >= $5.00` AND `Margin >= 25%` OR `CEO Score >= 70.0` with `Net Profit >= $0.00`.
- **Auto Reject Threshold**:
  - `Net Profit < $0.00` AND `CEO Score < 45.0`.

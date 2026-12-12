# AMMOS Permanent Capability Registry Report

## Overview

The **Permanent Capability Registry** (`backend/capability/capability_registry.py`) maintains lifecycle profiles for all technical and business skill capabilities inside AMMOS.

---

## Active Capability Maturity Profiles

| Capability Name | Domain | Confidence Score | Projects Completed | Avg Rating | Lifetime Revenue ($) | Lifetime Profit ($) | AI Automation % | Reusable Templates | AI Agents Assigned |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **PYTHON** | PROGRAMMING | 92.0% | 18 | 4.95 | $34,500.00 | $31,200.00 | 88.0% | 8 | 2 |
| **FASTAPI** | PROGRAMMING | 90.0% | 14 | 4.90 | $28,000.00 | $25,200.00 | 90.0% | 6 | 2 |
| **REACT** | PROGRAMMING | 88.0% | 12 | 4.85 | $22,500.00 | $19,800.00 | 85.0% | 5 | 1 |
| **NEXT.JS** | PROGRAMMING | 90.0% | 15 | 4.95 | $31,000.00 | $27,900.00 | 88.0% | 7 | 2 |
| **LOGO_DESIGN** | DESIGN | 95.0% | 24 | 4.98 | $14,200.00 | $13,100.00 | 92.0% | 12 | 2 |
| **BRANDING** | DESIGN | 90.0% | 10 | 4.90 | $16,500.00 | $14,800.00 | 85.0% | 4 | 1 |
| **POWER_BI** | ANALYTICS | 85.0% | 8 | 4.80 | $12,400.00 | $10,800.00 | 82.0% | 3 | 1 |
| **EXCEL** | ANALYTICS | 94.0% | 20 | 4.92 | $11,800.00 | $10,900.00 | 90.0% | 10 | 1 |
| **AUTOMATION**| AUTOMATION | 92.0% | 22 | 4.96 | $41,000.00 | $37,800.00 | 90.0% | 9 | 3 |
| **SEO** | MARKETING | 86.0% | 9 | 4.82 | $9,800.00 | $8,700.00 | 88.0% | 4 | 1 |
| **MARKETING** | MARKETING | 85.0% | 11 | 4.80 | $15,200.00 | $13,400.00 | 84.0% | 3 | 1 |
| **VIDEO_EDITING**| MEDIA | 68.0% | 3 | 4.50 | $3,200.00 | $2,500.00 | 65.0% | 1 | 0 |
| **3D_MODELING**| 3D_GRAPHICS | 52.0% | 1 | 4.20 | $1,200.00 | $800.00 | 45.0% | 0 | 0 |

---

## Automatic Feedback Loop & Evolution Rules

When a project is completed:
1. `record_project_completion()` updates the skill profile.
2. `confidence_score` increases (+0.8 points per successful delivery).
3. `automation_pct` improves (+1.0% per completed project).
4. Newly generated code/design templates and prompt assets are registered.
5. Lifetime revenue and net profit are accumulated.

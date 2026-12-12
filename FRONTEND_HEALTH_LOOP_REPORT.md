# FRONTEND HEALTH CHECK & RESTART LOOP FIX REPORT

## Executive Summary
A real runtime bug was detected in `scripts/bootstrap_supervisor.py` causing the Bootstrap Supervisor to get trapped in an infinite self-healing restart loop. The frontend UI was reported as **both healthy and failed** during the same execution loop.

This document details the root cause, systemic architectural fixes, verification steps, and operational policy rules added to prevent regression.

---

## 1. Root Cause Analysis

### Identified Causes:
1. **Redirect Handling Failure**: Next.js root route (`/`) performs an HTTP redirect (`307` / `308`) to `/dashboard`. `httpx.Client()` in `check_http_endpoint()` was called without `follow_redirects=True`, causing strict status code checks to evaluate redirects as failures or raise unhandled exceptions.
2. **Short Probe Timeout**: Probe timeout was set to `2.0s`. During initial dev mode compilation and asset bundling, Next.js responses exceed 2 seconds, causing `httpx` timeout exceptions.
3. **Contradictory Logic in Supervisor Loop**:
   - `start_or_reconnect_frontend()` checked `is_port_in_use(3000)` and printed `✅ Frontend UI is already running & healthy (Port 3000)`.
   - `self_healing_monitor_loop()` checked `check_http_endpoint("http://localhost:3000", timeout=2.0)` without fallback checks.
   - When the probe timed out, `self_healing_monitor_loop()` triggered a restart immediately every 5 seconds.
4. **Lack of Failure Threshold & Cooldown**: The supervisor restarted processes on a single failed probe without requiring consecutive failure threshold or enforcing a cooldown period between restarts.

---

## 2. Implemented Fixes in `bootstrap_supervisor.py`

### 1. Robust HTTP Probe (`check_http_endpoint`)
- Added `follow_redirects=True` to `httpx.Client()`.
- Increased probe timeout to `5.0s` (with `8.0s` compilation tolerance).
- Added retry mechanism (`retries=2`) to prevent transient network spikes from triggering restarts.

### 2. Comprehensive Frontend Health Check (`check_frontend_health`)
- Evaluates both `http://localhost:3000/dashboard` and `http://localhost:3000/`.
- Verifies TCP socket binding (`is_port_in_use(3000)`).
- If port 3000 is occupied and listening, **NEVER** spawns a duplicate `npm run dev` process (preventing `EADDRINUSE: address already in use :::3000` errors).

### 3. Consecutive Failure Threshold & Cooldown Guard
- Implemented `max_consecutive_failures = 3`: Self-healing is only triggered after 3 consecutive failed probes.
- Enforced `cooldown_seconds = 30.0`: A 30-second cooldown period between restart attempts prevents infinite restart thrashing.
- Added automatic failure counter reset upon probe recovery.

---

## 3. Custom Rule Added (`.agents/AGENTS.md`)

```markdown
# Workspace Rules & Customizations — AMMOS Platform

## Enterprise SaaS UI & API Architecture Rule
- **No Hardcoded Demo Feel**: No dashboard or widget should feel like static hardcoded demo data.
- **API Integration Readiness**: Every widget, chart, KPI card, and table must be structured around typed API data models and custom React hooks / state managers so that connecting to live backend endpoints (`/api/v1/...`) requires zero refactoring of UI components.
- **Enterprise Aesthetic**: Maintain Stripe, Linear, Vercel, and OpenAI platform level design quality (Deep Navy `#08111F`, Luxury Gold `#D4AF37`, glassmorphism, micro-animations, structured loading skeletons).
```

---

## 4. Verification & Status Log

| Probe / Check | Expected Behavior | Result | Status |
| :--- | :--- | :--- | :--- |
| **Redirect Probe** | `http://localhost:3000` -> `/dashboard` followed | 200 OK | ✅ PASSED |
| **Port Occupancy Check** | Port 3000 listening | Skip Duplicate Spawn | ✅ PASSED |
| **Consecutive Fail Threshold** | Probe failure < 3 times | No Restart Triggered | ✅ PASSED |
| **Single Bootstrap Run** | `python scripts/bootstrap_supervisor.py --once` | Completed Cleanly | ✅ PASSED |

---

## Final Status
# HEALTH CHECK VERIFIED

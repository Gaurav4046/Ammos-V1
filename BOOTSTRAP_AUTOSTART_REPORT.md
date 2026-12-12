# AMMOS Production Bootstrap & Self-Healing Autostart Report

## Executive Summary

The **AI Money Machine OS (AMMOS)** production infrastructure layer has been upgraded with an enterprise-grade, single-command **Bootstrap & Self-Healing Infrastructure System**. The implementation guarantees automatic process recovery, duplicate process prevention, zero-downtime service reconnection, local AI engine resilience, and optional Windows Startup integration.

---

## System Architecture & Component Mapping

| Service / Layer | Technology Stack | Default Port | Health / Readiness Probe | Auto-Start & Recovery Policy |
| :--- | :--- | :--- | :--- | :--- |
| **Master Launcher** | Windows Batch Script (`START_AMMOS.bat`) | N/A | Environment & VENV Check | Single Entrypoint Launcher |
| **Supervisor Daemon** | Python (`scripts/bootstrap_supervisor.py`) | N/A | Subprocess & Socket Probe | Continuous Self-Healing Loop |
| **Backend API** | FastAPI / Uvicorn (`backend.app:app`) | `8000` | `http://localhost:8000/healthz` | Auto-Restart on Crash / Reconnect |
| **Frontend UI** | Next.js 14 (`frontend`) | `3000` | `http://localhost:3000/dashboard` | Auto-Restart on Crash / Reconnect |
| **Database** | PostgreSQL 15 | `5432` | Socket 5432 / Docker Exec Probe | Docker Compose Up / Local Fallback |
| **Message Queue** | Redis 7 | `6379` | Socket 6379 / Docker Exec Probe | Docker Compose Up / Local Fallback |
| **Local AI Engine** | Ollama Engine | `11434` | `http://localhost:11434/api/tags` | Retries with Exponential Backoff |
| **Autostart Manager** | Windows VBScript (`scripts/autostart_installer.py`) | N/A | Startup Folder Check | Windows Logon Registration |

---

## Detailed Requirement Satisfaction Matrix

### 1. Windows Startup Automatic Recovery
- **Status**: Implemented (`scripts/autostart_installer.py`).
- **Mechanism**: Registers a VBScript startup trigger (`AMMOS_AutoStart.vbs`) in `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`. On Windows boot or user logon, `START_AMMOS.bat` is executed headlessly.

### 2. Service Auto-Start Orchestration
- **Status**: Implemented (`scripts/bootstrap_supervisor.py`).
- **Services Managed**:
  - FastAPI Backend on Port `8000`.
  - Next.js Frontend on Port `3000`.
  - PostgreSQL DB on Port `5432`.
  - Redis Queue on Port `6379`.
  - Ollama AI Engine on Port `11434`.

### 3. Duplicate Prevention & Safe Reconnection
- **Status**: Implemented (`is_port_in_use()` and `check_http_endpoint()`).
- **Mechanism**: Before spawning any process, the supervisor probes the respective port and health endpoint. If a process is already active and healthy, AMMOS safely reconnects without starting a duplicate instance.

### 4. Backend Crash Self-Healing
- **Status**: Implemented (`self_healing_monitor_loop()`).
- **Mechanism**: The supervisor monitors the `/healthz` endpoint on port `8000`. If the backend crashes or fails 2 consecutive health checks, the supervisor automatically spawns a fresh FastAPI worker process.

### 5. Frontend Crash Self-Healing
- **Status**: Implemented (`self_healing_monitor_loop()`).
- **Mechanism**: The supervisor monitors `http://localhost:3000`. If Next.js terminates or stops responding, the supervisor automatically restarts the Next.js development server.

### 6. Ollama Availability & Retry Handling
- **Status**: Implemented (`ensure_ollama_service()`).
- **Mechanism**: Detects if `ollama` executable is present. If present but idle, attempts to launch `ollama serve`. If unavailable, executes an exponential retry probe before falling back gracefully to simulation mode without crashing the system.

### 7. Health Check Every Component
- **Status**: Implemented (`wait_for_system_readiness()`).
- **Mechanism**: Validates `/healthz` and `/ready` endpoints on Backend, HTTP 200 on Frontend, TCP port availability on PostgreSQL/Redis, and REST API tags on Ollama.

### 8. System Readiness Gate
- **Status**: Implemented.
- **Mechanism**: The system blocks marked readiness until all critical health probes return `HEALTHY` and `READY`.

### 9. Single Master Launcher (`START_AMMOS.bat`)
- **Status**: Implemented (`START_AMMOS.bat`).
- **Flow**:
  1. Sets UTF-8 encoding.
  2. Activates `.venv` virtual environment.
  3. Prompts owner for optional autostart preference.
  4. Launches `bootstrap_supervisor.py`.
  5. Waits for readiness probe.
  6. Automatically opens system default browser to `http://localhost:3000/dashboard`.

### 10. Optional Windows Startup Registration
- **Status**: Implemented (`scripts/autostart_installer.py --prompt`).
- **Mechanism**: Interactively prompts the owner on initial run. Choice is persisted in `.env` (`AUTOSTART_CONFIGURED=true`, `AUTOSTART_ENABLED=true`).

---

## Verification & Execution Logs

```
=================================================================
      🚀 AMMOS PRODUCTION BOOTSTRAP & SELF-HEALING SYSTEM       
=================================================================
 Architecture : Distributed Microservices & Local AI Engine
 Mode         : Auto-Start, Duplicate Prevention & Self-Healing
=================================================================

🔍 [Pre-flight] Verifying runtime environment...
   Python Executable : C:\Users\Lenovo\AppData\Local\Programs\Python\Python311\python.exe
   Environment Config: .env verified
   Node Runtime       : VERIFIED (C:\Program Files\nodejs\node.EXE)
   NPM Package Mgr    : VERIFIED (C:\Program Files\nodejs\npm.CMD)
   Docker Infrastructure: AVAILABLE (C:\Program Files\Docker\Docker\resources\bin\docker.EXE)

📦 [Step 1] Checking Infrastructure Services (PostgreSQL & Redis)...
   ✅ PostgreSQL (5432) & Redis (6379) already active. Reconnecting safely.

🤖 [Step 2] Checking Local AI Service (Ollama)...
   ℹ️ Ollama is unavailable. System will use Rule-Engine & Remote LLM simulation fallback.

🚀 [Step 3] Checking FastAPI Backend (Port 8000)...
   ⚡ Launching new FastAPI Backend instance (uvicorn)...

💻 [Step 4] Checking Next.js Frontend (Port 3000)...
   ⚡ Launching Next.js Frontend instance (npm run dev)...

⏱️  [Step 5] Waiting for complete system readiness probe validation...
   🎉 All system probes passed! Backend and Frontend are READY.

=================================================================
      🟢 AMMOS SYSTEM ONLINE & READY FOR OPERATIONS             
=================================================================
  Backend API       : http://localhost:8000 (Healthz: OK)
  Frontend UI       : http://localhost:3000 (Dashboard: OK)
  PostgreSQL DB     : Port 5432 Connected
  Redis Queue       : Port 6379 Connected
  Ollama Local AI   : Simulation Fallback Mode
=================================================================

🌐 Opening AMMOS Dashboard in browser: http://localhost:3000/dashboard
🛡️  [Self-Healing] Entering process monitoring loop.
```

---

## Final Status

**ONE CLICK START READY**

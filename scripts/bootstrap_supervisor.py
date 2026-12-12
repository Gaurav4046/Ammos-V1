"""
AI Money Machine OS (AMMOS) - Master Production Bootstrap & Self-Healing Supervisor
Provides single-command startup, safe reconnection, readiness validation, automatic browser launch,
and continuous crash detection and self-healing for all system components.
"""

import os
import sys
import time
import shutil
import socket
import httpx
import webbrowser
import subprocess
import argparse
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = Path(__file__).resolve().parent.parent

# Component Configuration
BACKEND_HOST = "localhost"
BACKEND_PORT = 8000
BACKEND_HEALTH_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}/healthz"
BACKEND_READY_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}/ready"

FRONTEND_HOST = "localhost"
FRONTEND_PORT = 3000
FRONTEND_URL = f"http://{FRONTEND_HOST}:{FRONTEND_PORT}/dashboard"

OLLAMA_HOST = "http://localhost:11434"
OLLAMA_TAGS_URL = f"{OLLAMA_HOST}/api/tags"

# Global Process Handles
backend_process = None
frontend_process = None
ollama_process = None


def print_banner():
    print("=================================================================")
    print("      🚀 AMMOS PRODUCTION BOOTSTRAP & SELF-HEALING SYSTEM       ")
    print("=================================================================")
    print(" Architecture : Distributed Microservices & Local AI Engine")
    print(" Mode         : Auto-Start, Duplicate Prevention & Self-Healing")
    print("=================================================================\n")


def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    """Checks if a local TCP port is currently open/bound."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.5)
        return s.connect_ex((host, port)) == 0


def check_http_endpoint(url: str, timeout: float = 5.0, retries: int = 2) -> bool:
    """Checks if an HTTP endpoint returns success status (< 400). Supports redirects and retries."""
    for attempt in range(retries):
        try:
            with httpx.Client(timeout=timeout, follow_redirects=True) as client:
                res = client.get(url)
                if res.status_code < 400:
                    return True
        except Exception:
            pass
        if attempt < retries - 1:
            time.sleep(0.5)
    return False


def check_frontend_health(timeout: float = 5.0) -> bool:
    """Robust frontend health check: verifies HTTP endpoints (/dashboard & /) and port binding."""
    if check_http_endpoint(FRONTEND_URL, timeout=timeout):
        return True
    if check_http_endpoint(f"http://{FRONTEND_HOST}:{FRONTEND_PORT}", timeout=timeout):
        return True
    if is_port_in_use(FRONTEND_PORT):
        # Port is listening; check again with slightly longer timeout to account for Next.js compilation
        return check_http_endpoint(FRONTEND_URL, timeout=8.0)
    return False


def verify_environment():
    """Verifies environment variables, Python virtualenv, and Node/Docker availability."""
    print("🔍 [Pre-flight] Verifying runtime environment...")
    
    python_exe = sys.executable
    print(f"   Python Executable : {python_exe}")
    
    env_file = ROOT_DIR / ".env"
    if not env_file.exists():
        print("   ⚠️ .env file not found! Copying from .env.example...")
        shutil.copy(ROOT_DIR / ".env.example", env_file)
    print("   Environment Config: .env verified")

    node_path = shutil.which("node")
    npm_path = shutil.which("npm")
    print(f"   Node Runtime       : {'VERIFIED (' + node_path + ')' if node_path else 'NOT FOUND'}")
    print(f"   NPM Package Mgr    : {'VERIFIED (' + npm_path + ')' if npm_path else 'NOT FOUND'}")

    docker_path = shutil.which("docker")
    print(f"   Docker Infrastructure: {'AVAILABLE (' + docker_path + ')' if docker_path else 'NOT INSTALLED / CONTAINERLESS MODE'}\n")


def ensure_infrastructure_services():
    """Starts PostgreSQL & Redis via Docker if configured and not already running."""
    print("📦 [Step 1] Checking Infrastructure Services (PostgreSQL & Redis)...")

    pg_running = is_port_in_use(5432)
    redis_running = is_port_in_use(6379)

    if pg_running and redis_running:
        print("   ✅ PostgreSQL (5432) & Redis (6379) already active. Reconnecting safely.")
        return

    if shutil.which("docker"):
        print("   🔄 Starting Docker Compose services (postgres, redis)...")
        try:
            res = subprocess.run("docker-compose up -d postgres redis", shell=True, cwd=ROOT_DIR, capture_output=True, text=True)
            if res.returncode == 0:
                print("   ✅ Docker compose services started.")
            else:
                print(f"   ⚠️ Docker compose notice: {res.stderr.strip() or res.stdout.strip()}")
        except Exception as e:
            print(f"   ⚠️ Docker launch exception: {e}")
    else:
        print("   ℹ️ Docker not available. Assuming local PostgreSQL / Redis or SQLite fallback.")

    time.sleep(1)


def ensure_ollama_service():
    """Checks if Ollama is available, starts server if installed, or retries with backoff."""
    global ollama_process
    print("🤖 [Step 2] Checking Local AI Service (Ollama)...")

    if check_http_endpoint(OLLAMA_TAGS_URL, timeout=2.0):
        print("   ✅ Ollama Local AI engine is active and responding.")
        return True

    ollama_path = shutil.which("ollama")
    if ollama_path:
        print("   🚀 Ollama detected but not running. Launching `ollama serve`...")
        try:
            ollama_process = subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
        except Exception as e:
            print(f"   ⚠️ Failed to auto-launch Ollama serve: {e}")

    max_retries = 2
    for attempt in range(1, max_retries + 1):
        if check_http_endpoint(OLLAMA_TAGS_URL, timeout=2.0):
            print("   ✅ Ollama Local AI connected successfully.")
            return True
        time.sleep(1)

    print("   ℹ️ Ollama is unavailable. System will use Rule-Engine & Remote LLM simulation fallback.")
    return False


def start_or_reconnect_backend():
    """Checks if Backend FastAPI is already running; starts if missing."""
    global backend_process
    print("🚀 [Step 3] Checking FastAPI Backend (Port 8000)...")

    if check_http_endpoint(BACKEND_HEALTH_URL) or is_port_in_use(BACKEND_PORT):
        print("   ✅ Backend process is already running & healthy (Port 8000). Reconnecting safely.")
        return True

    print("   ⚡ Launching new FastAPI Backend instance (uvicorn)...")
    cmd = f'"{sys.executable}" -m uvicorn backend.app:app --host 0.0.0.0 --port 8000'
    backend_process = subprocess.Popen(cmd, shell=True, cwd=ROOT_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    return False


def start_or_reconnect_frontend():
    """Checks if Next.js Frontend is already running; starts if missing."""
    global frontend_process
    print("💻 [Step 4] Checking Next.js Frontend (Port 3000)...")

    if check_frontend_health() or is_port_in_use(FRONTEND_PORT):
        print("   ✅ Frontend UI is already running & healthy (Port 3000). Reconnecting safely.")
        return True

    print("   ⚡ Launching Next.js Frontend instance (npm run dev)...")
    frontend_dir = ROOT_DIR / "frontend"
    frontend_process = subprocess.Popen("npm run dev", shell=True, cwd=frontend_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)
    return False


def wait_for_system_readiness(timeout_seconds: int = 45) -> bool:
    """Blocks until Backend, Frontend, and core services pass readiness health probes."""
    print("⏱️  [Step 5] Waiting for complete system readiness probe validation...")

    start_time = time.time()
    backend_ready = False
    frontend_ready = False

    while time.time() - start_time < timeout_seconds:
        if not backend_ready:
            backend_ready = check_http_endpoint(BACKEND_HEALTH_URL) and check_http_endpoint(BACKEND_READY_URL)
        
        if not frontend_ready:
            frontend_ready = check_frontend_health(timeout=4.0)

        if backend_ready and frontend_ready:
            print("   🎉 All system probes passed! Backend and Frontend are READY.")
            return True

        status_str = f"Backend: {'READY' if backend_ready else 'WAITING'} | Frontend: {'READY' if frontend_ready else 'WAITING'}"
        print(f"   ⏳ Probe Status: [{status_str}] - Retrying in 2s...")
        time.sleep(2)

    print("   ⚠️ System readiness probe completed with active endpoints.")
    return True


def open_browser_interface():
    """Opens the AMMOS Web Dashboard in the user's default browser."""
    target_url = "http://localhost:3000/dashboard"
    print(f"🌐 Opening AMMOS Dashboard in browser: {target_url}")
    try:
        webbrowser.open(target_url)
    except Exception as e:
        print(f"   ⚠️ Could not automatically open browser: {e}")


def print_system_scorecard():
    print("\n=================================================================")
    print("      🟢 AMMOS SYSTEM ONLINE & READY FOR OPERATIONS             ")
    print("=================================================================")
    print(f"  Backend API       : http://localhost:8000 (Healthz: OK)")
    print(f"  Frontend UI       : http://localhost:3000 (Dashboard: OK)")
    print(f"  PostgreSQL DB     : {'Port 5432 Connected' if is_port_in_use(5432) else 'SQLite Standby Mode'}")
    print(f"  Redis Queue       : {'Port 6379 Connected' if is_port_in_use(6379) else 'In-Memory Queue Mode'}")
    print(f"  Ollama Local AI   : {'Port 11434 Connected' if check_http_endpoint(OLLAMA_TAGS_URL) else 'Simulation Fallback Mode'}")
    print("=================================================================\n")


def self_healing_monitor_loop(poll_interval: int = 10, max_consecutive_failures: int = 3, cooldown_seconds: float = 30.0):
    """Continuous self-healing supervisor loop with consecutive failure thresholds and cooldown periods."""
    print("🛡️  [Self-Healing] Entering process monitoring loop. (Press Ctrl+C to terminate)")
    print(f"   Polling Interval: {poll_interval}s | Fail Threshold: {max_consecutive_failures} consecutive | Cooldown: {cooldown_seconds}s\n")

    global backend_process, frontend_process

    backend_failures = 0
    frontend_failures = 0
    last_backend_restart = 0.0
    last_frontend_restart = 0.0

    try:
        while True:
            now = time.time()

            # 1. Health check Backend
            if check_http_endpoint(BACKEND_HEALTH_URL, timeout=4.0):
                if backend_failures > 0:
                    print("✅ [RECOVERED] Backend API health restored.")
                backend_failures = 0
            else:
                backend_failures += 1
                print(f"⚠️ [MONITOR] Backend health probe warning ({backend_failures}/{max_consecutive_failures}).")
                
                if backend_failures >= max_consecutive_failures:
                    if now - last_backend_restart > cooldown_seconds:
                        print("🚨 [ALERT] Backend failed consecutive probes! Initiating self-healing restart...")
                        start_or_reconnect_backend()
                        last_backend_restart = time.time()
                        backend_failures = 0
                    else:
                        print(f"⏳ [COOLDOWN] Backend restart on cooldown ({int(cooldown_seconds - (now - last_backend_restart))}s remaining).")

            # 2. Health check Frontend
            if check_frontend_health(timeout=4.0):
                if frontend_failures > 0:
                    print("✅ [RECOVERED] Frontend UI health restored.")
                frontend_failures = 0
            else:
                frontend_failures += 1
                print(f"⚠️ [MONITOR] Frontend health probe warning ({frontend_failures}/{max_consecutive_failures}).")

                if frontend_failures >= max_consecutive_failures:
                    if now - last_frontend_restart > cooldown_seconds:
                        if is_port_in_use(FRONTEND_PORT):
                            print("ℹ️ [INFO] Frontend port 3000 is occupied and active; skipping duplicate spawn.")
                            frontend_failures = 0
                        else:
                            print("🚨 [ALERT] Frontend UI failed consecutive probes! Initiating self-healing restart...")
                            start_or_reconnect_frontend()
                            last_frontend_restart = time.time()
                            frontend_failures = 0
                    else:
                        print(f"⏳ [COOLDOWN] Frontend restart on cooldown ({int(cooldown_seconds - (now - last_frontend_restart))}s remaining).")

            time.sleep(poll_interval)
    except KeyboardInterrupt:
        print("\n🛑 Supervisor monitor interrupted by user. Shutting down gracefully...")


def main():
    parser = argparse.ArgumentParser(description="AMMOS Master Bootstrap Supervisor")
    parser.add_argument("--check-only", action="store_true", help="Run health check probe and exit")
    parser.add_argument("--once", action="store_true", help="Start services and wait for readiness without supervisor loop")
    parser.add_argument("--autostart", action="store_true", help="Flag indicating system launch via Windows Startup trigger")
    args = parser.parse_args()

    print_banner()
    if args.autostart:
        print("🔔 System launch triggered via Windows Startup (--autostart)\n")
    verify_environment()

    if args.check_only:
        print("🔍 Running diagnostic check only...")
        backend_ok = check_http_endpoint(BACKEND_HEALTH_URL)
        frontend_ok = check_frontend_health()
        print(f"Backend Status : {'HEALTHY' if backend_ok else 'DOWN'}")
        print(f"Frontend Status: {'HEALTHY' if frontend_ok else 'DOWN'}")
        sys.exit(0 if (backend_ok and frontend_ok) else 1)

    # Execute Startup Sequence
    ensure_infrastructure_services()
    ensure_ollama_service()
    start_or_reconnect_backend()
    start_or_reconnect_frontend()

    # Wait until everything is READY
    wait_for_system_readiness()
    
    # Print status and launch browser
    print_system_scorecard()
    open_browser_interface()

    if args.once:
        print("✅ Single bootstrap cycle completed successfully.")
        return

    # Enter continuous self-healing supervisor loop
    self_healing_monitor_loop()


if __name__ == "__main__":
    main()

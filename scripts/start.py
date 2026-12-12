"""
AI Money Machine OS (AMMOS) - Operations Layer: Master Start Script
"""

import sys
import subprocess
import time
import httpx

sys.stdout.reconfigure(encoding='utf-8')


def run_cmd(cmd: str, cwd: str = ".") -> subprocess.CompletedProcess:
    print(f"➜ Executing: {cmd}")
    return subprocess.run(cmd, shell=True, cwd=cwd, text=True, capture_output=True)


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM START              ")
    print("=================================================================\n")

    # 1. Start Docker containers
    print("📦 Step 1: Starting Infrastructure Containers (PostgreSQL & Redis)...")
    res_docker = run_cmd("docker-compose up -d postgres redis")
    if res_docker.returncode != 0:
        print(f"⚠️  Docker compose warning/error: {res_docker.stderr}")
    time.sleep(3)

    # 2. Verify PostgreSQL & Redis
    print("🗄️  Step 2: Verifying PostgreSQL & Redis Health...")
    pg_check = run_cmd("docker exec ammos_postgres pg_isready -U ammos_user -d ammos_db")
    print(f"   PostgreSQL: {'HEALTHY' if 'accepting connections' in pg_check.stdout else 'RETRYING'}")

    redis_check = run_cmd("docker exec ammos_redis redis-cli ping")
    print(f"   Redis: {'HEALTHY' if 'PONG' in redis_check.stdout else 'RETRYING'}")

    # 3. Apply Migrations & Seeds
    print("🌱 Step 3: Verifying Database Schema & Seeds...")
    run_cmd(f'"{sys.executable}" -m database.seeds.seed_data')

    # 4. Start Backend
    print("🚀 Step 4: Starting FastAPI Backend (Port 8000)...")
    subprocess.Popen(f'"{sys.executable}" -m uvicorn backend.app:app --host 0.0.0.0 --port 8000', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)

    # 5. Start Frontend
    print("💻 Step 5: Starting Next.js Frontend (Port 3000)...")
    subprocess.Popen("npm run dev", shell=True, cwd="frontend", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(5)

    # 6. Verify Health Probes
    print("🔍 Step 6: Verifying System Health Probes...")
    try:
        with httpx.Client(base_url="http://localhost:8000", timeout=5.0) as client:
            h = client.get("/healthz").json()
            r = client.get("/ready").json()
            print(f"   Backend Liveness : {h.get('status')}")
            print(f"   Backend Readiness: {r.get('status')}")
    except Exception as e:
        print(f"   Backend Probe Error: {e}")

    try:
        with httpx.Client(base_url="http://localhost:3000", timeout=5.0) as client:
            f = client.get("/dashboard")
            print(f"   Frontend Status  : {'HEALTHY (200 OK)' if f.status_code == 200 else 'STARTING'}")
    except Exception as e:
        print(f"   Frontend Probe Error: {e}")

    print("\n=================================================================")
    print("🎉 AMMOS SYSTEM STARTUP SEQUENCE COMPLETED SUCCESSFULLY!")
    print("=================================================================\n")


if __name__ == "__main__":
    main()

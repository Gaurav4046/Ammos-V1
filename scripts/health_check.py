"""
AI Money Machine OS (AMMOS) - Operations Layer: Comprehensive Health Check Script
"""

import sys
import subprocess
import httpx

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - HEALTH CHECK              ")
    print("=================================================================\n")

    results = {}

    # 1. Backend /healthz & /ready
    try:
        with httpx.Client(base_url="http://localhost:8000", timeout=3.0) as client:
            h = client.get("/healthz").json()
            r = client.get("/ready").json()
            results["Backend API"] = f"HEALTHY ({h.get('status')})"
            results["Backend Readiness"] = f"READY ({r.get('status')})"
    except Exception:
        results["Backend API"] = "UNREACHABLE / DOWN"

    # 2. Frontend /dashboard
    try:
        with httpx.Client(base_url="http://localhost:3000", timeout=10.0) as client:
            f = client.get("/dashboard")
            results["Frontend UI"] = f"HEALTHY (HTTP {f.status_code})"
    except Exception:
        results["Frontend UI"] = "UNREACHABLE / DOWN"

    # 3. PostgreSQL
    pg = subprocess.run("docker exec ammos_postgres pg_isready -U ammos_user -d ammos_db", shell=True, capture_output=True, text=True)
    results["PostgreSQL DB"] = "HEALTHY" if "accepting connections" in pg.stdout else "UNHEALTHY"

    # 4. Redis
    rd = subprocess.run("docker exec ammos_redis redis-cli ping", shell=True, capture_output=True, text=True)
    results["Redis Queue"] = "HEALTHY (PONG)" if "PONG" in rd.stdout else "UNHEALTHY"

    # 5. Ollama
    try:
        with httpx.Client(base_url="http://localhost:11434", timeout=2.0) as client:
            ol = client.get("/api/tags")
            results["Ollama Local AI"] = "HEALTHY" if ol.status_code == 200 else "STANDBY"
    except Exception:
        results["Ollama Local AI"] = "STANDBY (Simulation Fallback Active)"

    # Print Summary Table
    for service, status in results.items():
        symbol = "✅" if "HEALTHY" in status or "READY" in status else "⚠️"
        print(f"{symbol} {service:<22}: {status}")
    print("\n=================================================================\n")


if __name__ == "__main__":
    main()

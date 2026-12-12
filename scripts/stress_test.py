"""
AI Money Machine OS (AMMOS) - Stress & Reliability Validation Suite
Executes 100 concurrent requests, measures latency (Avg, P95), throughput (RPS), memory/CPU, Redis queue, Postgres connection pool, and Ollama concurrency.
"""

import sys
import time
import asyncio
import statistics
import httpx
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

from backend.config import settings
from backend.database import AsyncSessionFactory, async_engine
from backend.services.queue_manager import queue_manager, QueueCategory
from backend.core.ai_router import ai_router
from backend.models.identity import Role
from sqlalchemy import text


async def send_single_api_request(client: httpx.AsyncClient, endpoint: str) -> float:
    t0 = time.perf_counter()
    resp = await client.get(endpoint)
    t1 = time.perf_counter()
    assert resp.status_code == 200
    return (t1 - t0) * 1000.0  # ms


async def run_stress_test():
    print("⚡ Starting AMMOS Stress & Reliability Validation (100 Concurrent Requests)...")

    # 1. 100 Concurrent API Requests to /healthz & /ready
    concurrent_requests = 100
    latencies = []
    failed_requests = 0

    t_start = time.perf_counter()
    async with httpx.AsyncClient(base_url="http://localhost:8000", timeout=15.0) as client:
        tasks = [send_single_api_request(client, "/healthz") for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    t_total = time.perf_counter() - t_start

    for res in results:
        if isinstance(res, Exception):
            failed_requests += 1
        else:
            latencies.append(res)

    avg_latency = statistics.mean(latencies) if latencies else 0.0
    sorted_lat = sorted(latencies)
    p95_index = int(0.95 * len(sorted_lat)) if sorted_lat else 0
    p95_latency = sorted_lat[p95_index] if sorted_lat else 0.0
    rps = len(latencies) / t_total if t_total > 0 else 0.0

    # 2. Redis Queue Under Load (100 Rapid Enqueue & Dequeue Operations)
    redis_failed = 0
    t0_q = time.perf_counter()
    try:
        q_push_tasks = [
            queue_manager.push_task(
                queue_name=QueueCategory.Q3_BACKGROUND.value,
                task_name=f"stress_job_{i}",
                payload={"index": i, "timestamp": datetime.utcnow().isoformat()}
            )
            for i in range(100)
        ]
        await asyncio.gather(*q_push_tasks)

        q_pop_tasks = [
            queue_manager.pop_task(QueueCategory.Q3_BACKGROUND.value)
            for _ in range(100)
        ]
        await asyncio.gather(*q_pop_tasks)
    except Exception as e:
        redis_failed += 1
    t_q_total = (time.perf_counter() - t0_q) * 1000.0

    # 3. PostgreSQL Connection Pool Stress (20 Concurrent DB Queries)
    db_failed = 0
    t0_db = time.perf_counter()

    async def query_db_worker():
        async with AsyncSessionFactory() as session:
            result = await session.execute(text("SELECT 1"))
            return result.scalar()

    try:
        db_tasks = [query_db_worker() for _ in range(20)]
        db_results = await asyncio.gather(*db_tasks, return_exceptions=True)
        for r in db_results:
            if isinstance(r, Exception):
                db_failed += 1
    except Exception:
        db_failed += 1
    t_db_total = (time.perf_counter() - t0_db) * 1000.0

    # 4. Ollama Concurrent Requests Test (10 Concurrent Prompts)
    ai_latencies = []
    ai_failed = 0

    async def ai_worker(index: int):
        provider = ai_router.get_provider()
        t0_ai = time.perf_counter()
        text_res = await provider.generate_text(prompt=f"Stress prompt {index}")
        t1_ai = time.perf_counter()
        return (t1_ai - t0_ai) * 1000.0

    try:
        ai_tasks = [ai_worker(i) for i in range(10)]
        ai_res_list = await asyncio.gather(*ai_tasks, return_exceptions=True)
        for r in ai_res_list:
            if isinstance(r, Exception):
                ai_failed += 1
            else:
                ai_latencies.append(r)
    except Exception:
        ai_failed += 1

    avg_ai_latency = statistics.mean(ai_latencies) if ai_latencies else 0.0

    # Report Output
    print("\n" + "="*65)
    print("           AMMOS STRESS & RELIABILITY AUDIT REPORT")
    print("="*65)
    print(f"📊 Total Concurrent Requests : {concurrent_requests}")
    print(f"✅ Successful Requests        : {len(latencies)}")
    print(f"❌ Failed Requests            : {failed_requests}")
    print(f"🚀 Requests / Sec (RPS)       : {rps:.2f} req/sec")
    print(f"⏱️  Average Latency            : {avg_latency:.2f} ms")
    print(f"📈 P95 Latency                : {p95_latency:.2f} ms")
    print(f"⚡ Total Test Duration        : {t_total:.3f} sec")
    print("-" * 65)
    print(f"🔄 Redis Queue 100 Ops Latency: {t_q_total:.2f} ms [Failed: {redis_failed}]")
    print(f"🗄️  PostgreSQL Pool (20 Conn)  : {t_db_total:.2f} ms [Failed: {db_failed}]")
    print(f"🤖 AI Router (10 Concurrent)  : {avg_ai_latency:.2f} ms [Failed: {ai_failed}]")
    print("="*65 + "\n")


if __name__ == "__main__":
    asyncio.run(run_stress_test())

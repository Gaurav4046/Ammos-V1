"""
AI Money Machine OS (AMMOS) - Operations Layer: Log Collection Script
"""

import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - LOG INSPECTION            ")
    print("=================================================================\n")

    print("📄 --- Docker Postgres Logs (Last 20 Lines) ---")
    res_pg = subprocess.run("docker logs --tail 20 ammos_postgres", shell=True, capture_output=True, text=True)
    print(res_pg.stdout)

    print("📄 --- Docker Redis Logs (Last 20 Lines) ---")
    res_rd = subprocess.run("docker logs --tail 20 ammos_redis", shell=True, capture_output=True, text=True)
    print(res_rd.stdout)

    print("\n=================================================================\n")


if __name__ == "__main__":
    main()

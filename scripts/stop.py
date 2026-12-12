"""
AI Money Machine OS (AMMOS) - Operations Layer: Master Stop Script
"""

import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')


def run_cmd(cmd: str) -> subprocess.CompletedProcess:
    print(f"➜ Executing: {cmd}")
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM STOP               ")
    print("=================================================================\n")

    print("🛑 Step 1: Stopping Python Backend Process (Port 8000 / Uvicorn)...")
    run_cmd('powershell -Command "Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"')
    run_cmd('powershell -Command "Get-CimInstance Win32_Process -Filter \\"Name = \'python.exe\' AND CommandLine LIKE \'%uvicorn%\'\\" | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"')

    print("🛑 Step 2: Stopping Node.js Frontend Process (Port 3000)...")
    run_cmd('powershell -Command "Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"')
    run_cmd('powershell -Command "Get-Process -Name node -ErrorAction SilentlyContinue | Stop-Process -Force"')

    print("🛑 Step 3: Stopping Docker Infrastructure Containers...")
    run_cmd("docker-compose stop")

    print("\n=================================================================")
    print("🛑 AMMOS SYSTEM SHUTDOWN COMPLETED CLEANLY!")
    print("=================================================================\n")


if __name__ == "__main__":
    main()

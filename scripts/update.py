"""
AI Money Machine OS (AMMOS) - Operations Layer: System Update Script
"""

import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM UPDATE             ")
    print("=================================================================\n")

    print("📥 Step 1: Pulling Latest Source Code...")
    subprocess.run("git pull", shell=True)

    print("📦 Step 2: Updating Python Dependencies...")
    subprocess.run(f'"{sys.executable}" -m pip install -r requirements.txt', shell=True)

    print("🔄 Step 3: Restarting Core Services...")
    subprocess.run(f'"{sys.executable}" -m scripts.restart', shell=True)

    print("\n=================================================================")
    print("✅ AMMOS SYSTEM UPDATE & RESTART COMPLETED!")
    print("=================================================================\n")


if __name__ == "__main__":
    main()

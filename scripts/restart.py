"""
AI Money Machine OS (AMMOS) - Operations Layer: Master Restart Script
"""

import sys
import subprocess
import time

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM RESTART            ")
    print("=================================================================\n")

    print("🔄 Executing Stop Sequence...")
    subprocess.run(f'"{sys.executable}" -m scripts.stop', shell=True)

    time.sleep(3)

    print("🔄 Executing Start Sequence...")
    subprocess.run(f'"{sys.executable}" -m scripts.start', shell=True)


if __name__ == "__main__":
    main()

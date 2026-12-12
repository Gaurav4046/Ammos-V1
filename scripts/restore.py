"""
AI Money Machine OS (AMMOS) - Operations Layer: Database Restore Script
"""

import sys
import os
import glob
import subprocess

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM RESTORE            ")
    print("=================================================================\n")

    backups = sorted(glob.glob("storage/backups/ammos_db_*.sql"), reverse=True)

    if not backups:
        print("⚠️ No backup files found in storage/backups/")
        return

    latest_backup = backups[0]
    print(f"🔄 Restoring Database from Latest Backup: {latest_backup}...")

    cmd = f"Get-Content '{latest_backup}' -Raw | docker exec -i ammos_postgres psql -U ammos_user -d ammos_db"
    res = subprocess.run(f"powershell -Command \"{cmd}\"", shell=True, capture_output=True, text=True)

    if res.returncode == 0:
        print("✅ Database Restored Successfully!")
    else:
        print(f"⚠️ Restore Output/Warning: {res.stderr}")

    print("\n=================================================================\n")


if __name__ == "__main__":
    main()

"""
AI Money Machine OS (AMMOS) - Operations Layer: Database & Config Backup Script
"""

import sys
import os
import subprocess
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')


def main():
    print("=================================================================")
    print("         AMMOS PRODUCTION OPERATIONS - SYSTEM BACKUP             ")
    print("=================================================================\n")

    os.makedirs("storage/backups", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_backup_file = f"storage/backups/ammos_db_{timestamp}.sql"

    print(f"📦 Step 1: Exporting PostgreSQL Database to {db_backup_file}...")
    res = subprocess.run(f"docker exec ammos_postgres pg_dump -U ammos_user -d ammos_db > {db_backup_file}", shell=True, capture_output=True, text=True)

    if os.path.exists(db_backup_file) and os.path.getsize(db_backup_file) > 0:
        print(f"✅ Database Backup Created Successfully! ({os.path.getsize(db_backup_file)} bytes)")
    else:
        print(f"⚠️ Backup Warning: {res.stderr}")

    print("\n=================================================================\n")


if __name__ == "__main__":
    main()

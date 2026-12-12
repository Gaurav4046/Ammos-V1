"""
AMMOS Intelligent Storage Manager Service
Provider-agnostic storage abstraction, monitoring, classification, retention rules,
and future 15 GB target warning engine.
"""

import os
import shutil
import hashlib
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

FUTURE_TARGET_BYTES = 15 * 1024 * 1024 * 1024  # 15 GB in bytes

class StorageProviderInterface:
    """Base class for storage provider adapters (Local, Google Drive, S3, etc.)."""
    def get_metrics(self) -> Dict[str, Any]:
        raise NotImplementedError

class LocalStorageAdapter(StorageProviderInterface):
    """Local file system storage adapter."""
    def __init__(self, root_path: str):
        self.root_path = root_path

    def get_metrics(self) -> Dict[str, Any]:
        total, used, free = shutil.disk_usage(self.root_path)
        usage_pct = round((used / total) * 100, 2) if total > 0 else 0
        return {
            "provider": "Local Storage",
            "total_bytes": total,
            "used_bytes": used,
            "free_bytes": free,
            "usage_pct": usage_pct
        }

class StorageManager:
    """Intelligent Storage Manager for AMMOS."""
    
    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = workspace_root or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.adapter = LocalStorageAdapter(self.workspace_root)
        self.retention_policies = {
            "TEMPORARY": {"max_age_days": 7, "auto_clean": True},
            "OBSOLETE": {"max_age_days": 14, "auto_clean": True},
            "DUPLICATE": {"max_age_days": 30, "auto_clean": False},
            "USEFUL": {"max_age_days": 90, "auto_clean": False},
            "OWNER_ONLY": {"max_age_days": None, "auto_clean": False},
            "IMPORTANT": {"max_age_days": None, "auto_clean": False},
            "CRITICAL": {"max_age_days": None, "auto_clean": False},
        }

    def get_storage_status(self) -> Dict[str, Any]:
        metrics = self.adapter.get_metrics()
        used = metrics["used_bytes"]
        total = metrics["total_bytes"]
        usage_pct = metrics["usage_pct"]

        if usage_pct >= 95:
            status = "RED"
        elif usage_pct >= 85:
            status = "ORANGE"
        elif usage_pct >= 70:
            status = "YELLOW"
        else:
            status = "GREEN"

        # Calculate Future 15 GB Target Projections
        reduction_required = max(0, used - FUTURE_TARGET_BYTES)
        
        return {
            **metrics,
            "status": status,
            "future_15gb_target_bytes": FUTURE_TARGET_BYTES,
            "reduction_required_bytes": reduction_required,
            "reduction_required_mb": round(reduction_required / (1024 * 1024), 2),
            "projected_within_target": used <= FUTURE_TARGET_BYTES,
            "warning": used > FUTURE_TARGET_BYTES
        }

    def classify_filepath(self, rel_path: str) -> str:
        p = rel_path.replace("\\", "/")
        if p in [".env", "backend/config.py", "backend/security.py", "backend/app.py"] or p.startswith(".git/"):
            return "CRITICAL"
        if p.startswith("backend/") or p.startswith("frontend/app/") or p.startswith("frontend/components/"):
            return "IMPORTANT"
        if p.endswith("_REPORT.md") or p.endswith("_PLAN.md") or p.startswith("docs/"):
            return "OWNER_ONLY" if ("OWNER" in p or "BUSINESS" in p) else "USEFUL"
        if p.startswith(".pytest_cache") or p.endswith(".pyc") or p.endswith(".log") or "/scratch/" in p or p.startswith("tmp/"):
            return "TEMPORARY"
        if p.endswith(".bak") or p.endswith(".old") or p.endswith("~"):
            return "OBSOLETE"
        return "UNKNOWN"

    def scan_storage_files(self) -> Dict[str, Any]:
        categories = {
            "CRITICAL": [], "IMPORTANT": [], "USEFUL": [],
            "TEMPORARY": [], "DUPLICATE": [], "OBSOLETE": [],
            "OWNER_ONLY": [], "UNKNOWN": []
        }
        
        file_hashes: Dict[str, str] = {}
        total_tracked_bytes = 0

        for root, dirs, files in os.walk(self.workspace_root):
            if 'node_modules' in root or '.venv' in root or '.git' in root or '.next' in root:
                continue
            for f in files:
                full_path = os.path.join(root, f)
                rel_path = os.path.relpath(full_path, self.workspace_root).replace("\\", "/")
                try:
                    size = os.path.getsize(full_path)
                    total_tracked_bytes += size
                    cat = self.classify_filepath(rel_path)
                    if cat not in ["CRITICAL", "IMPORTANT", "OWNER_ONLY"] and size <= 5 * 1024 * 1024:
                        digest = hashlib.sha256()
                        with open(full_path, "rb") as hf:
                            for chunk in iter(lambda: hf.read(65536), b""):
                                digest.update(chunk)
                        file_hash = digest.hexdigest()
                        if file_hash in file_hashes:
                            cat = "DUPLICATE"
                        else:
                            file_hashes[file_hash] = rel_path
                    categories[cat].append({"path": rel_path, "size": size})
                except Exception:
                    pass

        return {
            "total_tracked_bytes": total_tracked_bytes,
            "total_tracked_mb": round(total_tracked_bytes / (1024 * 1024), 2),
            "categories": categories,
            "counts": {c: len(items) for c, items in categories.items()}
        }

    def execute_authorized_cleanup(self, category: str, requested_by_role: str) -> Dict[str, Any]:
        """Bulk cleanup requires CEO authorization."""
        if requested_by_role != "CEO":
            return {
                "success": False,
                "error": "CEO role authorization required for bulk storage cleanup."
            }

        if category in ["CRITICAL", "IMPORTANT", "OWNER_ONLY", "UNKNOWN"]:
            return {
                "success": False,
                "error": f"Category '{category}' is protected and cannot be automatically deleted."
            }

        scan = self.scan_storage_files()
        targets = scan["categories"].get(category, [])
        deleted_count = 0
        reclaimed_bytes = 0

        for item in targets:
            full_p = os.path.join(self.workspace_root, item["path"])
            try:
                if os.path.exists(full_p):
                    os.remove(full_p)
                    deleted_count += 1
                    reclaimed_bytes += item["size"]
            except Exception as e:
                logger.error(f"Failed to delete {full_p}: {e}")

        return {
            "success": True,
            "category": category,
            "deleted_count": deleted_count,
            "reclaimed_bytes": reclaimed_bytes,
            "reclaimed_mb": round(reclaimed_bytes / (1024 * 1024), 2)
        }

# Global Instance
storage_manager = StorageManager()

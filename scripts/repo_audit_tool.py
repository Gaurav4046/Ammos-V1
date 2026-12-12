"""
AMMOS Phase 2.75 — Repository Audit & Intelligence Script
Audits duplicates, report version families, dead code, file classifications, and storage candidates.
"""

import os
import hashlib
import json
import re
from typing import Dict, List, Any

WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CRITICAL_PATHS = [
    "backend/app.py",
    "backend/main.py",
    "backend/config.py",
    "backend/security.py",
    "backend/services/identity_service.py",
    "backend/services/storage_manager.py",
    "frontend/app/layout.tsx",
    "frontend/app/page.tsx",
    ".env",
    "requirements.txt",
    "Dockerfile",
    "docker-compose.yml"
]

REPORT_VERSIONS_MAP = {
    "HST_SYSTEM_SCORECARD": [
        "SYSTEM_SCORECARD_FINAL.md",
        "SYSTEM_SCORECARD_UPDATED.md",
        "UPDATED_SYSTEM_SCORECARD.md",
        "MODULE_SCORECARD.md"
    ],
    "PHASE_2_REPORTS": [
        "HYBRID_PHASE_2_IMPLEMENTATION_REPORT.md",
        "HYBRID_PHASE_2_PRODUCTION_FINALIZATION_REPORT.md",
        "ENTERPRISE_VALIDATION_REPORT.md"
    ],
    "OWNER_EXPERIENCE": [
        "OWNER_EXPERIENCE_PHASE1_REPORT.md",
        "OWNER_EXPERIENCE_PHASE1_5_REPORT.md",
        "OWNER_JOURNEY_AUDIT.md"
    ]
}

def get_file_hash(filepath: str) -> str:
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception:
        return ""

def classify_file(rel_path: str, size: int) -> str:
    rel_path_norm = rel_path.replace("\\", "/")
    
    if rel_path_norm in CRITICAL_PATHS or rel_path_norm.startswith(".git/"):
        return "CRITICAL"
    if rel_path_norm.startswith("backend/") or rel_path_norm.startswith("frontend/app/") or rel_path_norm.startswith("frontend/components/"):
        return "IMPORTANT"
    if rel_path_norm.endswith("_REPORT.md") or rel_path_norm.endswith("_PLAN.md") or rel_path_norm.startswith("docs/"):
        return "OWNER_ONLY" if "OWNER" in rel_path_norm or "BUSINESS" in rel_path_norm else "USEFUL"
    if rel_path_norm.startswith(".pytest_cache") or rel_path_norm.endswith(".pyc") or rel_path_norm.endswith(".log") or "/scratch/" in rel_path_norm or rel_path_norm.startswith("tmp/"):
        return "TEMPORARY"
    if rel_path_norm.endswith(".bak") or rel_path_norm.endswith(".old") or rel_path_norm.endswith("~"):
        return "OBSOLETE"
    
    return "UNKNOWN"

def run_repo_audit() -> Dict[str, Any]:
    file_hashes: Dict[str, List[str]] = {}
    total_files = 0
    total_bytes = 0
    classifications: Dict[str, List[Dict[str, Any]]] = {
        "CRITICAL": [], "IMPORTANT": [], "USEFUL": [],
        "TEMPORARY": [], "DUPLICATE": [], "OBSOLETE": [],
        "OWNER_ONLY": [], "UNKNOWN": []
    }
    
    for root, dirs, files in os.walk(WORKSPACE_ROOT):
        if 'node_modules' in root or '.venv' in root or '.git' in root or '.next' in root:
            continue
            
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, WORKSPACE_ROOT)
            
            try:
                stat = os.stat(full_path)
                size = stat.st_size
                total_files += 1
                total_bytes += size
                
                # Check Hash Duplicates
                h = get_file_hash(full_path)
                if h:
                    if h not in file_hashes:
                        file_hashes[h] = []
                    file_hashes[h].append(rel_path)
                
                cat = classify_file(rel_path, size)
                classifications[cat].append({
                    "path": rel_path.replace("\\", "/"),
                    "size": size,
                    "mtime": stat.st_mtime
                })
            except Exception:
                pass

    duplicates = []
    for h, paths in file_hashes.items():
        if len(paths) > 1:
            duplicates.append({
                "hash": h,
                "authoritative": paths[0],
                "duplicates": paths[1:]
            })
            for dup in paths[1:]:
                classifications["DUPLICATE"].append({"path": dup.replace("\\", "/"), "reason": f"Identical SHA-256 hash to {paths[0]}"})

    # Audit Report Families
    report_audit = {}
    for family, files in REPORT_VERSIONS_MAP.items():
        existing = []
        for r in files:
            p = os.path.join(WORKSPACE_ROOT, r)
            if os.path.exists(p):
                existing.append({
                    "file": r,
                    "size": os.path.getsize(p),
                    "mtime": os.path.getmtime(p)
                })
        existing.sort(key=lambda x: x["mtime"], reverse=True)
        report_audit[family] = {
            "authoritative": existing[0]["file"] if existing else None,
            "superseded": [e["file"] for e in existing[1:]] if len(existing) > 1 else []
        }

    return {
        "total_files": total_files,
        "total_bytes": total_bytes,
        "total_mb": round(total_bytes / (1024 * 1024), 2),
        "duplicates": duplicates,
        "report_families": report_audit,
        "classifications": {cat: len(items) for cat, items in classifications.items()},
        "classification_details": classifications
    }

if __name__ == "__main__":
    results = run_repo_audit()
    print(json.dumps(results, indent=2))

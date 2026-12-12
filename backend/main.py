"""
AI Money Machine OS (AMMOS) - Canonical Entrypoint Re-Export
Delegates to backend.app so both `uvicorn backend.main:app` and `uvicorn backend.app:app`
serve the single unified FastAPI application.
"""

from backend.app import app, create_app

__all__ = ["app", "create_app"]

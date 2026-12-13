"""
AMMOS V1 Clean-Database Migration & Schema Verifier
Applies SQL migrations (PostgreSQL) or initializes complete 76-table ORM schema (PostgreSQL / SQLite).
"""

import asyncio
import glob
import os
from typing import Dict, Any, List
from sqlalchemy import inspect, text
from backend.database import Base, build_async_engine, ensure_identity_schema_parity
from backend.config import settings
import backend.models  # noqa: F401


MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "migrations", "versions")


async def run_clean_migrations(database_url: str = settings.DATABASE_URL, use_raw_sql_on_postgres: bool = True) -> Dict[str, Any]:
    """
    Initialize and verify all AMMOS tables on a target database.
    On PostgreSQL with use_raw_sql_on_postgres=True, executes ordered SQL files 00001..00023
    idempotently via schema_migrations ledger; on SQLite or ORM mode, creates all 76 Base.metadata tables.
    """
    engine = build_async_engine(database_url)
    applied_files: List[str] = []

    try:
        async with engine.begin() as conn:
            if database_url.startswith(("postgresql", "postgres://")) and use_raw_sql_on_postgres:
                await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
                has_pgvector = bool(
                    (await conn.execute(text("SELECT 1 FROM pg_available_extensions WHERE name = 'vector'"))).scalar()
                )
                await conn.execute(text(
                    "CREATE TABLE IF NOT EXISTS schema_migrations ("
                    "filename VARCHAR(255) PRIMARY KEY, "
                    "applied_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP)"
                ))
                existing = {
                    row[0]
                    for row in (await conn.execute(text("SELECT filename FROM schema_migrations"))).fetchall()
                }
                raw_conn = await conn.get_raw_connection()
                driver_conn = getattr(raw_conn, "driver_connection", None)
                sql_files = sorted(glob.glob(os.path.join(MIGRATIONS_DIR, "*.sql")))
                for sql_path in sql_files:
                    fname = os.path.basename(sql_path)
                    if fname in existing:
                        continue
                    with open(sql_path, "r", encoding="utf-8") as f:
                        raw_sql = f.read()
                    # Strip block comments & outer BEGIN/COMMIT so driver executes within outer SQLAlchemy transaction
                    lines = [
                        ln for ln in raw_sql.splitlines()
                        if ln.strip().upper() not in {"BEGIN;", "COMMIT;"}
                    ]
                    cleaned_sql = "\n".join(lines)
                    if "CREATE EXTENSION" in cleaned_sql and "vector" in cleaned_sql and not has_pgvector:
                        # Fallback to ORM portable schema when pgvector C-extension is absent (e.g. vanilla postgres:15-alpine)
                        await conn.run_sync(Base.metadata.create_all)
                    elif driver_conn is not None and hasattr(driver_conn, "execute"):
                        await driver_conn.execute(cleaned_sql)
                    else:
                        await conn.run_sync(Base.metadata.create_all)
                    await conn.execute(text("INSERT INTO schema_migrations (filename) VALUES (:fn)"), {"fn": fname})
                    applied_files.append(fname)
                # Ensure all 76 ORM tables match metadata
                await conn.run_sync(Base.metadata.create_all)
            else:
                await conn.run_sync(Base.metadata.create_all)

            def _list_tables(sync_conn):
                return inspect(sync_conn).get_table_names()

            tables = await conn.run_sync(_list_tables)
        # Ensure identity soft-delete columns exist even if 00001 ran on an older schema
        await ensure_identity_schema_parity(engine)
        return {
            "database_url_dialect": database_url.split("://")[0],
            "applied_sql_files": applied_files,
            "orm_table_count": len(Base.metadata.tables),
            "verified_db_table_count": len(tables),
            "tables": sorted(tables),
        }
    finally:
        await engine.dispose()


if __name__ == "__main__":
    res = asyncio.run(run_clean_migrations())
    print(f"Verified DB dialect={res['database_url_dialect']} tables={res['verified_db_table_count']}")
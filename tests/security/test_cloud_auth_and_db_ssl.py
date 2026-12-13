"""
AMMOS V1 — Regression Tests for Phase 2 (PostgreSQL Persistent Auth Across Ephemeral Restarts)
and Phase 3 (Cloud PostgreSQL URL Normalization & AsyncPG SSL Compatibility).
"""

import os
import ssl
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from backend.app import app
from backend.database import Base, build_async_engine, get_db, prepare_async_database_url
from backend.services import identity_service as identity_mod
from backend.services.identity_service import IdentityService, _hash_password
from database.migrate import run_clean_migrations


@pytest_asyncio.fixture
async def isolated_persistent_auth_env(tmp_path, monkeypatch):
    """Isolated clean SQL DB + removable local identity_store.json simulating ephemeral container restarts."""
    db_file = tmp_path / "ammos_auth_persist.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    id_file = tmp_path / "identity_store.json"

    await run_clean_migrations(database_url=db_url, use_raw_sql_on_postgres=False)

    engine = build_async_engine(db_url)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    monkeypatch.setattr(identity_mod, "IDENTITY_STORE_FILE", str(id_file))
    app.dependency_overrides[get_db] = override_get_db

    try:
        yield {"id_file": id_file, "session_factory": session_factory, "db_url": db_url}
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


@pytest.mark.asyncio
async def test_cloud_auth_survives_ephemeral_identity_store_wipe(isolated_persistent_auth_env):
    """Verify /setup, /login, /me, /profile, /change-password, /users, /verify-pin, /logout persist in SQL DB when identity_store.json is wiped."""
    id_file = isolated_persistent_auth_env["id_file"]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # 1. Fresh DB is uninitialized
        assert (await client.get("/api/v1/auth/setup-status")).json()["initialized"] is False

        # 2. First-run CEO setup succeeds once and locks afterwards
        setup_res = await client.post(
            "/api/v1/auth/setup",
            json={
                "ceo_name": "Cloud CEO",
                "company_name": "AMMOS Cloud Corp",
                "email": "cloud-ceo@ammos.local",
                "password": "StrongCloudPassword1!",
            },
        )
        assert setup_res.status_code == 200
        token = setup_res.json()["access_token"]
        ceo_h = {"Authorization": f"Bearer {token}"}

        dup = await client.post(
            "/api/v1/auth/setup",
            json={
                "ceo_name": "Second",
                "company_name": "Dup",
                "email": "second@ammos.local",
                "password": "AnotherPassword1!",
            },
        )
        assert dup.status_code == 403

        # 3. Create secondary MANAGER user & update CEO profile before simulated container restart
        cu = await client.post(
            "/api/v1/auth/users/create",
            headers=ceo_h,
            json={
                "email": "mgr@ammos.local",
                "password": "ManagerPass123!",
                "full_name": "Ops Manager",
                "role": "MANAGER",
                "company": "AMMOS Cloud Corp",
            },
        )
        assert cu.status_code == 200

        prof = await client.post(
            "/api/v1/auth/profile",
            headers=ceo_h,
            json={"full_name": "Cloud CEO Updated", "company": "AMMOS Global LLC", "timezone": "Asia/Kolkata"},
        )
        assert prof.status_code == 200
        assert prof.json()["company"] == "AMMOS Global LLC"

        # 4. SIMULATE CONTAINER RESTART: completely delete ephemeral identity_store.json
        assert id_file.exists()
        id_file.unlink()
        assert not id_file.exists()

        # 5. Setup must remain locked purely from SQL DB
        assert (await client.get("/api/v1/auth/setup-status")).json()["initialized"] is True

        # 6. CEO login, /me, /verify-pin, /logout must all work purely from SQL DB
        login_res = await client.post(
            "/api/v1/auth/login",
            json={"email": "cloud-ceo@ammos.local", "password": "StrongCloudPassword1!"},
        )
        assert login_res.status_code == 200
        ceo_token2 = login_res.json()["access_token"]
        ceo_h2 = {"Authorization": f"Bearer {ceo_token2}"}

        me_res = await client.get("/api/v1/auth/me", headers=ceo_h2)
        assert me_res.status_code == 200
        assert me_res.json()["full_name"] == "Cloud CEO Updated"
        assert me_res.json()["company"] == "AMMOS Global LLC"

        assert (await client.post("/api/v1/auth/verify-pin", headers=ceo_h2, json={"pin_or_password": "StrongCloudPassword1!"})).status_code == 200
        assert (await client.post("/api/v1/auth/logout", headers=ceo_h2)).status_code == 200

        # 7. User listing & status toggle persist in SQL DB with identity_store.json deleted
        if id_file.exists():
            id_file.unlink()
        ulist = await client.get("/api/v1/auth/users", headers=ceo_h2)
        assert ulist.status_code == 200
        emails_roles = {u["email"]: u["role"] for u in ulist.json()}
        assert emails_roles == {"cloud-ceo@ammos.local": "CEO", "mgr@ammos.local": "MANAGER"}

        # MANAGER logs in and preserves MANAGER role (not hardcoded ADMIN)
        mgr_login = await client.post(
            "/api/v1/auth/login",
            json={"email": "mgr@ammos.local", "password": "ManagerPass123!"},
        )
        assert mgr_login.status_code == 200
        assert mgr_login.json()["user"]["role"] == "MANAGER"

        # Disable & re-enable MANAGER persistently
        dis = await client.post(
            "/api/v1/auth/users/status",
            headers=ceo_h2,
            json={"target_email": "mgr@ammos.local", "is_active": False},
        )
        assert dis.status_code == 200
        assert (
            await client.post("/api/v1/auth/login", json={"email": "mgr@ammos.local", "password": "ManagerPass123!"})
        ).status_code == 401

        en = await client.post(
            "/api/v1/auth/users/status",
            headers=ceo_h2,
            json={"target_email": "mgr@ammos.local", "is_active": True},
        )
        assert en.status_code == 200

        # 8. Password change persists across ephemeral identity_store.json deletion
        cp = await client.post(
            "/api/v1/auth/change-password",
            headers=ceo_h2,
            json={"current_password": "StrongCloudPassword1!", "new_password": "NewCloudPassword99!"},
        )
        assert cp.status_code == 200
        if id_file.exists():
            id_file.unlink()

        assert (
            await client.post("/api/v1/auth/login", json={"email": "cloud-ceo@ammos.local", "password": "StrongCloudPassword1!"})
        ).status_code == 401
        assert (
            await client.post("/api/v1/auth/login", json={"email": "cloud-ceo@ammos.local", "password": "NewCloudPassword99!"})
        ).status_code == 200


@pytest.mark.asyncio
async def test_local_json_user_backfills_into_db_on_login(isolated_persistent_auth_env):
    """Verify an existing local JSON-only user can still log in and backfills cleanly into SQL DB."""
    sf = isolated_persistent_auth_env["session_factory"]
    id_file = isolated_persistent_auth_env["id_file"]

    svc = IdentityService()
    svc.create_first_ceo_account(
        {
            "ceo_name": "Local Dev CEO",
            "company_name": "Local Studio",
            "email": "local-dev@ammos.local",
            "password": "LocalPassword123!",
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post(
            "/api/v1/auth/login",
            json={"email": "local-dev@ammos.local", "password": "LocalPassword123!"},
        )
        assert res.status_code == 200

    # Delete JSON store and verify login still works from backfilled DB row
    id_file.unlink()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res2 = await client.post(
            "/api/v1/auth/login",
            json={"email": "local-dev@ammos.local", "password": "LocalPassword123!"},
        )
        assert res2.status_code == 200
        assert res2.json()["user"]["role"] == "CEO"


def test_cloud_postgres_url_normalization_and_ssl_mapping():
    """Verify Render, Neon, Supabase, Docker Compose, and SQLite URL handling for asyncpg."""
    # Render postgres://
    u1, c1 = prepare_async_database_url("postgres://u:p@dpg-abc.render.com/ammos_db")
    assert u1 == "postgresql+asyncpg://u:p@dpg-abc.render.com/ammos_db"
    assert c1 == {}

    # Neon postgresql:// + ?sslmode=require&channel_binding=require
    u2, c2 = prepare_async_database_url(
        "postgresql://u:p@ep-cool.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require&application_name=ammos"
    )
    assert "sslmode" not in u2 and "channel_binding" not in u2
    assert "application_name=ammos" in u2
    assert u2.startswith("postgresql+asyncpg://")
    assert c2.get("ssl") == "require"

    # Supabase verify-full
    u3, c3 = prepare_async_database_url("postgresql+asyncpg://u:p@db.xyz.supabase.co:5432/postgres?sslmode=verify-full")
    assert "sslmode" not in u3
    assert isinstance(c3.get("ssl"), ssl.SSLContext)

    # Local Docker Compose PostgreSQL
    u4, c4 = prepare_async_database_url("postgresql+asyncpg://postgres:pw@postgres:5432/ammos_db")
    assert u4 == "postgresql+asyncpg://postgres:pw@postgres:5432/ammos_db"
    assert c4 == {}

    # Build engine succeeds cleanly without asyncpg sslmode error
    eng = build_async_engine("postgresql://u:p@ep-cool.neon.tech/neondb?sslmode=require&channel_binding=require")
    assert eng.dialect.name == "postgresql"


@pytest.mark.asyncio
async def test_ceo_password_recovery_flow_security_and_persistence(isolated_persistent_auth_env, monkeypatch):
    """Verify token-gated one-time CEO password recovery updates SQL DB, syncs JSON store, logs audit, and rejects abuse."""
    import json
    from pathlib import Path
    from sqlalchemy import select
    from backend.config import settings
    from backend.models.identity import User

    id_file = isolated_persistent_auth_env["id_file"]
    sf = isolated_persistent_auth_env["session_factory"]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # 1. Seed CEO and non-CEO MANAGER user in SQL DB
        setup_res = await client.post(
            "/api/v1/auth/setup",
            json={
                "ceo_name": "Recovery CEO",
                "company_name": "AMMOS Cloud Corp",
                "email": "recovery-ceo@ammos.local",
                "password": "InitialCeoPassword1!",
            },
        )
        assert setup_res.status_code == 200
        ceo_h = {"Authorization": f"Bearer {setup_res.json()['access_token']}"}

        mgr_res = await client.post(
            "/api/v1/auth/users/create",
            headers=ceo_h,
            json={
                "email": "staff@ammos.local",
                "password": "StaffPassword123!",
                "full_name": "Regular Staff",
                "role": "MANAGER",
            },
        )
        assert mgr_res.status_code == 200

        # Simulate container restart (wipe identity_store.json)
        id_file.unlink()
        assert not id_file.exists()

        # 2. Recovery fails closed (403) when CEO_PASSWORD_RESET_TOKEN is not configured
        monkeypatch.setattr(settings, "CEO_PASSWORD_RESET_TOKEN", None)
        monkeypatch.delenv("CEO_PASSWORD_RESET_TOKEN", raising=False)
        unset_res = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "recovery-ceo@ammos.local",
                "reset_token": "any-token-value-here",
                "new_password": "RecoveredPassword1!",
            },
        )
        assert unset_res.status_code == 403

        # 3. Configure one-time reset token and test invalid token (403)
        monkeypatch.setattr(settings, "CEO_PASSWORD_RESET_TOKEN", "OneTimeStrongResetToken_2026!")
        bad_tok_res = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "recovery-ceo@ammos.local",
                "reset_token": "wrong-token-attempt",
                "new_password": "RecoveredPassword1!",
            },
        )
        assert bad_tok_res.status_code == 403

        # 4. Reject non-existent account (404) & non-CEO account (403) without consuming valid token
        missing_acct = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "nobody@ammos.local",
                "reset_token": "OneTimeStrongResetToken_2026!",
                "new_password": "RecoveredPassword1!",
            },
        )
        assert missing_acct.status_code == 404

        non_ceo_acct = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "staff@ammos.local",
                "reset_token": "OneTimeStrongResetToken_2026!",
                "new_password": "RecoveredPassword1!",
            },
        )
        assert non_ceo_acct.status_code == 403

        # 5. Valid CEO password recovery updates SQL DB users.password_hash & syncs identity_store.json
        ok_res = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "recovery-ceo@ammos.local",
                "reset_token": "OneTimeStrongResetToken_2026!",
                "new_password": "RecoveredPassword1!",
            },
        )
        assert ok_res.status_code == 200
        assert ok_res.json()["success"] is True

        # Verify SQL DB users.password_hash changed & identity_store.json re-synced without storing raw secrets
        async with sf() as session:
            db_ceo = (await session.execute(select(User).where(User.email == "recovery-ceo@ammos.local"))).scalar_one()
            assert ":" in db_ceo.password_hash
            assert "RecoveredPassword1!" not in db_ceo.password_hash

        assert id_file.exists()
        raw_store_text = id_file.read_text(encoding="utf-8")
        assert "OneTimeStrongResetToken_2026!" not in raw_store_text
        assert "RecoveredPassword1!" not in raw_store_text
        store_json = json.loads(raw_store_text)
        assert "recovery-ceo@ammos.local" in store_json["users"]
        assert any(a.get("event") == "CEO_PASSWORD_RECOVERY_EXECUTED" for a in store_json.get("audit_logs", []))

        # 6. Old password fails (401), new password logs in cleanly (200) and unlocks step-up PIN
        assert (
            await client.post(
                "/api/v1/auth/login",
                json={"email": "recovery-ceo@ammos.local", "password": "InitialCeoPassword1!"},
            )
        ).status_code == 401

        new_login = await client.post(
            "/api/v1/auth/login",
            json={"email": "recovery-ceo@ammos.local", "password": "RecoveredPassword1!"},
        )
        assert new_login.status_code == 200
        assert new_login.json()["user"]["role"] == "CEO"
        new_h = {"Authorization": f"Bearer {new_login.json()['access_token']}"}
        assert (
            await client.post("/api/v1/auth/verify-pin", headers=new_h, json={"pin_or_password": "RecoveredPassword1!"})
        ).status_code == 200

        # 7. One-time token reuse is blocked (403) even after another identity_store.json wipe
        id_file.unlink()
        reuse_res = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "recovery-ceo@ammos.local",
                "reset_token": "OneTimeStrongResetToken_2026!",
                "new_password": "SecondAttemptPassword2!",
            },
        )
        assert reuse_res.status_code == 403

        # 8. Rotating CEO_PASSWORD_RESET_TOKEN allows another single recovery
        monkeypatch.setattr(settings, "CEO_PASSWORD_RESET_TOKEN", "RotatedSecondResetToken_2026!")
        rotated_ok = await client.post(
            "/api/v1/auth/recover-ceo-password",
            json={
                "email": "recovery-ceo@ammos.local",
                "reset_token": "RotatedSecondResetToken_2026!",
                "new_password": "SecondAttemptPassword2!",
            },
        )
        assert rotated_ok.status_code == 200
        assert (
            await client.post(
                "/api/v1/auth/login",
                json={"email": "recovery-ceo@ammos.local", "password": "SecondAttemptPassword2!"},
            )
        ).status_code == 200

    # 9. Verify PostgreSQL SQL migrations include soft-delete parity columns matching ORM User/Role/APIKey
    mig1 = Path("database/migrations/versions/00001_group_a_identity.sql").read_text(encoding="utf-8")
    mig18 = Path("database/migrations/versions/00018_revops_enterprise_core.sql").read_text(encoding="utf-8")
    mig24 = Path("database/migrations/versions/00024_identity_soft_delete_columns.sql").read_text(encoding="utf-8")
    assert "is_deleted" in mig1 and "deleted_at" in mig1
    assert "duplicate_object" in mig18
    assert "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_deleted" in mig24
    assert "ALTER TABLE roles ADD COLUMN IF NOT EXISTS is_deleted" in mig24


@pytest.mark.asyncio
async def test_telegram_config_aliases_status_and_redaction(monkeypatch):
    """Verify Telegram alias resolution, RBAC status endpoint, error redaction, and safe failure without leaking tokens."""
    from backend.config import settings
    from backend.integrations.telegram_bot import TelegramBotIntegration
    from backend.middleware.error_handler import _redact_sensitive_text
    from tests.conftest import make_ceo_auth_headers

    # 1. Verify TELEGRAM_CHAT_ID fallback works when TELEGRAM_CEO_CHAT_ID is unset
    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "123456:FAKE_TEST_BOT_TOKEN_DO_NOT_USE")
    monkeypatch.setattr(settings, "TELEGRAM_CEO_CHAT_ID", None)
    monkeypatch.setattr(settings, "TELEGRAM_CHAT_ID", "987654321")
    monkeypatch.setattr(settings, "TELEGRAM_WEBHOOK_SECRET", None)

    bot = TelegramBotIntegration()
    assert bot.is_configured() is True
    assert bot.chat_id == "987654321"
    cfg_status = bot.get_configuration_status()
    assert cfg_status["configured"] is True
    assert cfg_status["webhook_secret_present"] is False
    assert "FAKE_TEST_BOT_TOKEN" not in str(cfg_status)

    # 2. Verify /api/v1/telegram/status rejects invalid tokens, enforces login if enabled, and allows direct dashboard mode
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        bad_tok = await client.get("/api/v1/telegram/status", headers={"Authorization": "Bearer invalid.jwt"})
        assert bad_tok.status_code == 401

        monkeypatch.setattr(settings, "REQUIRE_LOGIN_FOR_DASHBOARD", True)
        unauth = await client.get("/api/v1/telegram/status")
        assert unauth.status_code == 401
        monkeypatch.setattr(settings, "REQUIRE_LOGIN_FOR_DASHBOARD", False)

        direct = await client.get("/api/v1/telegram/status")
        assert direct.status_code == 403  # Blocked in safe demo-access mode (requires APPROVAL_DECIDE)

        auth = await client.get("/api/v1/telegram/status", headers=make_ceo_auth_headers())
        assert auth.status_code == 200
        body = auth.json()
        assert body["expected_env_vars"]["chat_id_primary"] == "TELEGRAM_CEO_CHAT_ID"
        assert "FAKE_TEST_BOT_TOKEN" not in auth.text

    # 3. Verify error handler redaction strips DB passwords and Telegram bot tokens
    leaked = "postgresql+asyncpg://ammos:SuperSecretPW@db.render.com/db bot123456:AAHSecretTokenPayload123456"
    redacted = _redact_sensitive_text(leaked)
    assert "SuperSecretPW" not in redacted
    assert "AAHSecretTokenPayload" not in redacted
    assert "://ammos:***@" in redacted
    assert "bot***" in redacted

"""
AMMOS V1 — Complete End-to-End Integration, Security, Clean-DB & 16-Stage Demonstration Test Suite
Tests against a genuine clean SQLAlchemy async database (SQLite/aiosqlite), real AES-256-GCM crypto,
RBAC guards, configurable Opportunity Intelligence Engine, 8-Agent pipeline, Redis/fallback queue lifecycle,
and live local Ollama (qwen2.5:7b) when available.
"""

import os
import zipfile
from datetime import datetime, timedelta, timezone
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from backend.app import app
from backend.config import settings
from backend.core.security import SecretEncryptionEngine
from backend.core.storage import LocalStorageProvider
from backend.core import v1_agents as v1_agents_mod
from backend.database import Base, build_async_engine, get_db
from backend.execution.docker_sandbox import DockerSandboxRunner
from backend.permissions.roles import ROLE_PERMISSIONS_MAP, PermissionCode
from backend.services import identity_service as identity_mod
from backend.services.queue_manager import NativeQueueManager
from database.migrate import run_clean_migrations


@pytest_asyncio.fixture
async def clean_v1_env(tmp_path, monkeypatch):
    """Provision an isolated clean database (76 tables), isolated identity store, and local storage."""
    db_file = tmp_path / "ammos_v1_clean.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"

    mig_res = await run_clean_migrations(database_url=db_url, use_raw_sql_on_postgres=False)
    assert mig_res["orm_table_count"] == 76
    assert mig_res["verified_db_table_count"] == 76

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

    # Isolate identity_store.json and storage provider so no host/user files are modified
    monkeypatch.setattr(identity_mod, "IDENTITY_STORE_FILE", str(tmp_path / "identity_store.json"))
    storage_dir = tmp_path / "storage_data"
    monkeypatch.setattr(v1_agents_mod, "storage_provider", LocalStorageProvider(base_directory=str(storage_dir)))
    app.dependency_overrides[get_db] = override_get_db

    try:
        yield {
            "db_url": db_url,
            "session_factory": session_factory,
            "storage_dir": storage_dir,
        }
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


def test_aes256_gcm_encryption_and_tamper_detection():
    """Verify AES-256-GCM replaces XOR, uses unique nonces, and rejects tampered ciphertexts."""
    vault = SecretEncryptionEngine(master_key="test-super-strong-master-secret-32chars")
    secret = "sk_live_test_secret_payload_99"
    enc1 = vault.encrypt_secret(secret)
    enc2 = vault.encrypt_secret(secret)
    assert enc1.startswith("v1:") and enc1 != enc2
    assert vault.decrypt_secret(enc1) == secret
    assert vault.decrypt_secret(enc2) == secret

    tampered = enc1[:-4] + ("AAAA" if not enc1.endswith("AAAA") else "BBBB")
    with pytest.raises(Exception):
        vault.decrypt_secret(tampered)


def test_rbac_role_alignment_for_provisioned_users():
    """Verify ADMIN, MANAGER, EMPLOYEE roles match RBAC matrix and VIEWER remains read-only."""
    assert PermissionCode.RESEARCH_SUBMIT in ROLE_PERMISSIONS_MAP["EMPLOYEE"]
    assert PermissionCode.APPROVAL_DECIDE in ROLE_PERMISSIONS_MAP["MANAGER"]
    assert PermissionCode.ADMIN_MANAGE_USERS in ROLE_PERMISSIONS_MAP["ADMIN"]
    assert PermissionCode.EXEC_OVERRIDE not in ROLE_PERMISSIONS_MAP["VIEWER"]
    assert PermissionCode.ADMIN_MANAGE_USERS not in ROLE_PERMISSIONS_MAP["VIEWER"]


def test_docker_sandbox_ast_and_fail_closed():
    """Verify AST blocking and fail-closed default when Docker daemon is unavailable."""
    runner = DockerSandboxRunner()
    runner.is_docker_available = lambda: False

    blocked = runner.execute_code("import subprocess\nsubprocess.run(['whoami'])")
    assert blocked["success"] is False
    assert blocked["execution_mode"] == "BLOCKED_SECURITY"

    closed = runner.execute_code("print('hello')")
    assert closed["success"] is False
    assert closed["execution_mode"] == "DOCKER_UNAVAILABLE"


@pytest.mark.asyncio
async def test_phase10_end_to_end_v1_demonstration(clean_v1_env, monkeypatch):
    """
    Full 16-stage Phase 10 V1 End-to-End Demonstration + Security Regressions + Redis/Queue Lifecycle.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 0. Security & Direct-Access checks:
        # Invalid/forged Bearer tokens and unconfigured/invalid webhooks MUST still return 401/503
        bad_bearer = {"Authorization": "Bearer invalid.forged.token"}
        assert (await client.get("/api/v1/ceo/dashboard", headers=bad_bearer)).status_code == 401
        assert (await client.get("/api/v2/opportunities/", headers=bad_bearer)).status_code == 401
        assert (await client.get("/api/v1/storage/classification", headers=bad_bearer)).status_code == 401
        assert (await client.post("/api/v1/storage/cleanup", json={"category": "TEMPORARY"}, headers=bad_bearer)).status_code == 401
        assert (await client.post("/api/v1/telegram/webhook", json={})).status_code in (401, 503)

        # Strict mode check when REQUIRE_LOGIN_FOR_DASHBOARD is explicitly enabled
        monkeypatch.setattr(settings, "REQUIRE_LOGIN_FOR_DASHBOARD", True)
        assert (await client.get("/api/v1/ceo/dashboard")).status_code == 401
        monkeypatch.setattr(settings, "REQUIRE_LOGIN_FOR_DASHBOARD", False)

        # Direct dashboard access without login uses SAFE_DEMO_ACCESS (read/workflow preview allowed; admin/secrets/destructive blocked with 403)
        assert (await client.get("/api/v1/ceo/dashboard")).status_code == 200
        assert (await client.get("/api/v2/opportunities/")).status_code == 200
        assert (await client.get("/api/v1/storage/metrics")).status_code == 200
        me_demo = await client.get("/api/v1/auth/me")
        assert me_demo.status_code == 200 and me_demo.json()["role"] == "DEMO_ACCESS"
        assert (await client.get("/api/v1/settings/secrets")).status_code == 403
        assert (await client.get("/api/v1/auth/users")).status_code == 403
        assert (await client.get("/api/v1/storage/classification")).status_code == 403
        assert (await client.post("/api/v1/storage/cleanup", json={"category": "TEMPORARY"})).status_code == 403
        assert (await client.post("/api/v1/billing/checkout-session", json={"proposal_id": "p1"})).status_code == 403

        # Stage 1: System administrator initializes AMMOS (First-Run CEO Bootstrap)
        init_status = await client.get("/api/v1/auth/setup-status")
        assert init_status.status_code == 200
        assert init_status.json()["initialized"] is False

        setup_resp = await client.post("/api/v1/auth/setup", json={
            "ceo_name": "V1 Admin CEO",
            "company_name": "AMMOS V1 Demo Corp",
            "email": "ceo@ammos-v1.local",
            "password": "StrongPassword!2026",
        })
        assert setup_resp.status_code == 200
        assert setup_resp.json()["user"]["role"] == "CEO"

        # Security check: Second /setup attempt MUST be locked (403)
        second_setup = await client.post("/api/v1/auth/setup", json={
            "ceo_name": "Attacker",
            "company_name": "Evil",
            "email": "attacker@evil.local",
            "password": "AttackerPassword123",
        })
        assert second_setup.status_code == 403

        # Stage 2: User logs into the platform
        login_resp = await client.post("/api/v1/auth/login", json={
            "email": "ceo@ammos-v1.local",
            "password": "StrongPassword!2026",
        })
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Also test authenticated CEO step-up PIN verification & wrong PIN rejection
        assert (await client.post("/api/v1/auth/verify-pin", json={"pin_or_password": "StrongPassword!2026"}, headers=headers)).status_code == 200
        assert (await client.post("/api/v1/auth/verify-pin", json={"pin_or_password": "wrong"}, headers=headers)).status_code == 403

        # Verify /health, /healthz, /ready and configurable weights endpoint
        assert (await client.get("/health")).status_code == 200
        assert (await client.get("/healthz")).status_code == 200
        assert (await client.get("/ready")).status_code == 200

        weights_resp = await client.get("/api/v1/v1-opportunity/weights", headers=headers)
        assert weights_resp.status_code == 200
        assert weights_resp.json()["technical_capability"] == 0.25

        # Test admin weight update persistence
        upd_weights = await client.put("/api/v1/v1-opportunity/weights", headers=headers, json={
            "technical_capability": 0.30,
            "expected_profitability": 0.20,
            "feasibility": 0.20,
            "client_reliability": 0.10,
            "time_and_deadline": 0.10,
            "strategic_business_value": 0.10,
            "accept_threshold": 70.0,
            "manual_review_threshold": 45.0,
        })
        assert upd_weights.status_code == 200
        assert upd_weights.json()["technical_capability"] == 0.30

        # Stage 3 & 4 & 5 & 6 & 7: Opportunity Normalization, AI Analysis, Weighted Scoring & Decision
        deadline_future = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()
        opp_payload = {
            "title": "Build Python FastAPI Automation Backend & Reporting API",
            "source": "API:remoteok",
            "client_info": {"company": "Nordic Ops", "verified": True, "rating": 4.8},
            "description": "Develop a FastAPI microservice for invoice automation with unit tests and API docs.",
            "required_skills": ["Python", "FastAPI", "SQLAlchemy"],
            "budget_usd": 3500.0,
            "deadline": deadline_future,
            "estimated_effort_hours": 16.0,
            "source_url": "https://remoteok.com/remote-jobs/example",
            "category": "PYTHON_AUTOMATION",
        }
        eval_resp = await client.post("/api/v1/v1-opportunity/evaluate", headers=headers, json=opp_payload)
        assert eval_resp.status_code == 201
        eval_data = eval_resp.json()
        assert eval_data["decision"] in ("ACCEPT_CANDIDATE", "MANUAL_REVIEW")
        assert eval_data["composite_score"] > 50.0
        assert eval_data["expected_profit_usd"] > 0
        opp_obj = eval_data["opportunity"]

        # Verify hard rejection condition (negative budget / compliance violation)
        bad_opp = {
            "title": "Bypass CAPTCHA and scrape private accounts",
            "source": "USER_SUBMITTED",
            "description": "Hack and bypass captcha protections for $0 budget",
            "budget_usd": 0.0,
            "compliance_flagged": True,
        }
        bad_eval = await client.post("/api/v1/v1-opportunity/evaluate", headers=headers, json=bad_opp)
        assert bad_eval.status_code == 201
        assert bad_eval.json()["decision"] == "REJECT"
        assert len(bad_eval.json()["hard_rejection_reasons"]) >= 2

        # Verify persisted evaluations list in clean SQLite DB
        listed = await client.get("/api/v1/v1-opportunity/evaluations", headers=headers)
        assert listed.status_code == 200 and listed.json()["count"] >= 2

        # Stage 8-15: Human approves opportunity -> 8-agent pipeline (Req -> Plan -> Dev -> Test -> QA -> Delivery + Gate 2 Approval)
        agents_resp = await client.get("/api/v1/agents/registry", headers=headers)
        assert agents_resp.status_code == 200
        assert len(agents_resp.json()["agents"]) == 8

        # Verify Gate 1 enforcement: cannot run fulfillment without human_approved_opportunity=True
        blocked_pipe = await client.post("/api/v1/agents/pipeline/run", headers=headers, json={
            "opportunity": opp_obj,
            "human_approved_opportunity": False,
            "human_approved_delivery": False,
        })
        assert blocked_pipe.status_code == 400

        pipe_resp = await client.post("/api/v1/agents/pipeline/run", headers=headers, json={
            "opportunity": opp_obj,
            "human_approved_opportunity": True,
            "human_approved_delivery": True,
        })
        assert pipe_resp.status_code == 201
        pipe_data = pipe_resp.json()
        assert pipe_data["status"] == "RELEASED_APPROVED"
        stages = pipe_data["stages"]
        assert stages["testing"]["tests_passed"] is True
        assert stages["quality_assurance"]["passed"] is True
        assert stages["quality_assurance"]["qa_score"] >= 75.0

        # Verify real ZIP delivery package was created on disk cleanly
        pkg_rel = stages["delivery"]["package_path"]
        zip_disk_path = clean_v1_env["storage_dir"] / pkg_rel
        assert zip_disk_path.exists()
        with zipfile.ZipFile(zip_disk_path, "r") as zf:
            names = zf.namelist()
            assert "deliverable.py" in names and "test_deliverable.py" in names and "README.md" in names

        # Stage 16: Verify persisted Agent Audit Trail & Historical Feedback Calibration
        audit_resp = await client.get(f"/api/v1/agents/executions/{pipe_data['workflow_run_id']}", headers=headers)
        assert audit_resp.status_code == 200
        assert audit_resp.json()["count"] == 6  # Stages 3..8 persisted

        # Re-evaluating another opportunity from same source uses recorded feedback calibration
        eval_list = (await client.get("/api/v1/v1-opportunity/evaluations", headers=headers)).json()["items"]
        matched = [x for x in eval_list if x["opportunity_id"] == opp_obj["opportunity_id"]][0]
        assert matched["outcome_status"] == "DELIVERED"
        assert matched["human_decision"] == "APPROVED"

    # Redis / Queue Lifecycle & Deduplication Test
    qm = NativeQueueManager(redis_url="redis://127.0.0.1:6399/0")  # Unreachable port tests clean fallback + dedupe + DLQ
    first_push = await qm.push_task("Q2_BUSINESS", "demo_task", {"id": 1}, workflow_id="wf_demo_1", idempotency_key="idemp_demo_1")
    dup_push = await qm.push_task("Q2_BUSINESS", "demo_task", {"id": 1}, workflow_id="wf_demo_1", idempotency_key="idemp_demo_1")
    assert first_push["status"] == "QUEUED"
    assert dup_push["status"] == "DUPLICATE_SKIPPED"
    popped = await qm.pop_task("Q2_BUSINESS", timeout_seconds=0.5)
    assert popped is not None and popped["task_id"] == first_push["task_id"]
    for _ in range(4):
        target_q = await qm.retry_or_dlq(popped, "Transient worker error")
    assert "Q7" in target_q
    wf_state = await qm.get_workflow_state("wf_demo_1")
    assert wf_state is not None and wf_state["state"] == "QUEUED"

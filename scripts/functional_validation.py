"""
AI Money Machine OS (AMMOS) - Master Functional Validation Suite
Executes real E2E functional checks across all 10 core components.
"""

import sys
import asyncio
import uuid
import httpx
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

from backend.config import settings
from backend.database import AsyncSessionFactory, async_engine, Base
from backend.core.ai_router import ai_router, OllamaAIProvider
from agents.prompt_loader import prompt_loader
from backend.services.queue_manager import queue_manager, QueueCategory
from backend.integrations.telegram_bot import telegram_bot
from backend.services.requirement_service import RequirementService
from backend.services.proposal_service import ProposalService
from backend.models.identity import Role
from backend.models.opportunity import AgencyOpportunity
from sqlalchemy import text


async def run_functional_validation():
    results = {}
    print("🚀 Starting AMMOS Master Functional Validation Sequence...\n")

    # Reset and Sync Database Tables to match ORM Models 100%
    async with async_engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE;"))
        await conn.execute(text("CREATE SCHEMA public;"))
        await conn.run_sync(Base.metadata.create_all)

    # 1. Prompt Loader Test
    try:
        prompt_text = await prompt_loader.load_prompt_template("agency/requirement_analysis_prompt.md", {"title": "Test Requirement", "description": "Test Desc", "category": "AI", "budget": 1000.0})
        assert len(prompt_text) > 0
        results["1. Prompt Loader"] = {"status": "PASSED", "details": f"Loaded template ({len(prompt_text)} chars)"}
    except Exception as e:
        results["1. Prompt Loader"] = {"status": "FAILED", "details": str(e)}

    # 2. Database CRUD Test
    try:
        async with AsyncSessionFactory() as session:
            test_role = Role(name=f"TEST_ROLE_{uuid.uuid4().hex[:8]}", description="Functional Validation Role")
            session.add(test_role)
            await session.commit()
            await session.refresh(test_role)
            role_id = test_role.id

            # Read
            fetched = await session.get(Role, role_id)
            assert fetched is not None

            # Update
            fetched.description = "Updated Description"
            await session.commit()

            # Delete
            await session.delete(fetched)
            await session.commit()
            results["2. Database"] = {"status": "PASSED", "details": "Create, Read, Update, Delete verified cleanly"}
    except Exception as e:
        results["2. Database"] = {"status": "FAILED", "details": str(e)}

    # 3. Redis / Queue Engine Test
    try:
        task = await queue_manager.push_task(
            queue_name=QueueCategory.Q1_EXECUTIVE.value,
            task_name="functional_validation_task",
            payload={"test": "data", "timestamp": datetime.utcnow().isoformat()}
        )
        assert task and "task_id" in task
        popped = await queue_manager.pop_task(QueueCategory.Q1_EXECUTIVE.value)
        assert popped is not None
        results["3. Redis / Queue"] = {"status": "PASSED", "details": f"Pushed & Popped task: {task['task_id']}"}
    except Exception as e:
        results["3. Redis / Queue"] = {"status": "FAILED", "details": str(e)}

    # 4. Telegram Integration Test
    try:
        card_res = await telegram_bot.send_interactive_card(
            title="AMMOS E2E Functional Validation Probe",
            summary="Testing CEO Approval Dispatch Card Pipeline.",
            entity_type="SYSTEM_TEST",
            entity_id=f"test_{uuid.uuid4().hex[:6]}",
            proposed_price=4999.00,
            proposed_timeline="Instant",
        )
        results["4. Telegram Bot"] = {"status": "PASSED", "details": f"Dispatched card payload: {card_res[:30]}..."}
    except Exception as e:
        results["4. Telegram Bot"] = {"status": "FAILED", "details": str(e)}

    # 5. Ollama & AI Router Test
    try:
        provider = ai_router.get_provider()
        gen_text = await provider.generate_text(prompt="Respond with: AMMOS AI Router Status OK")
        assert len(gen_text) > 0
        results["5. Ollama / AI Router"] = {"status": "PASSED", "details": f"Generated: '{gen_text[:40].strip()}...'"}
    except Exception as e:
        results["5. Ollama / AI Router"] = {"status": "FAILED", "details": str(e)}

    # 6. Requirement Service Test
    opp_id = None
    try:
        async with AsyncSessionFactory() as session:
            # Create dummy opportunity with all required non-null fields
            opp = AgencyOpportunity(
                source_platform="UPWORK",
                client_name="Acme Corp",
                title="Etsy Digital Product Store Automation",
                description="Build an automated pipeline to generate digital product templates and sync with Etsy.",
                category="AUTOMATION",
                budget=2500.0
            )
            session.add(opp)
            await session.commit()
            await session.refresh(opp)
            opp_id = opp.id

            req_service = RequirementService(session)
            analysis = await req_service.analyze_opportunity_requirements(opp_id)
            assert analysis is not None
            results["6. Requirement Service"] = {"status": "PASSED", "details": f"Generated Analysis ID: {analysis.id}"}
    except Exception as e:
        results["6. Requirement Service"] = {"status": "FAILED", "details": str(e)}

    # 7. Proposal Service Test
    try:
        assert opp_id is not None
        async with AsyncSessionFactory() as session:
            prop_service = ProposalService(session)
            proposal = await prop_service.generate_proposal(opp_id)
            assert proposal is not None
            results["7. Proposal Service"] = {"status": "PASSED", "details": f"Generated Proposal ID: {proposal.id}, Price: ${proposal.proposed_price}"}
    except Exception as e:
        results["7. Proposal Service"] = {"status": "FAILED", "details": str(e)}

    # 8. REST API Endpoints Verification
    try:
        async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
            h_resp = await client.get("/healthz")
            r_resp = await client.get("/ready")
            assert h_resp.status_code == 200
            assert r_resp.status_code == 200
            results["8. REST API"] = {"status": "PASSED", "details": f"/healthz: {h_resp.json()['status']}, /ready: {r_resp.json()['status']}"}
    except Exception as e:
        results["8. REST API"] = {"status": "FAILED", "details": str(e)}

    # 9. Next.js Frontend Probe
    try:
        async with httpx.AsyncClient(base_url="http://localhost:3000") as client:
            f_resp = await client.get("/dashboard")
            assert f_resp.status_code == 200
            results["9. Frontend UI"] = {"status": "PASSED", "details": f"Dashboard HTTP {f_resp.status_code} OK ({len(f_resp.text)} bytes)"}
    except Exception as e:
        results["9. Frontend UI"] = {"status": "FAILED", "details": str(e)}

    # Summary Output
    print("\n" + "="*65)
    print("      AMMOS MASTER FUNCTIONAL VALIDATION RESULTS")
    print("="*65)
    all_passed = True
    for comp, res in results.items():
        status_symbol = "✅" if res["status"] == "PASSED" else "❌"
        if res["status"] != "PASSED":
            all_passed = False
        print(f"{status_symbol} {comp:<24}: [{res['status']}] {res['details']}")
    print("="*65 + "\n")

    if all_passed:
        print("🎉 ALL 9 CORE SUBSYSTEM FUNCTIONAL CHECKS ARE 100% GREEN!\n")


if __name__ == "__main__":
    asyncio.run(run_functional_validation())

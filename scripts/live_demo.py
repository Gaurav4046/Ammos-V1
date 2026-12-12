"""
AMMOS v2.0 - Live End-to-End Workflow Demo Script
Demonstrates real pipeline execution:
RSS Connector -> Requirement Analysis -> Ollama AI Proposal -> Action Card -> Execution -> Physical Artifacts.
"""

import sys
import asyncio
import json

sys.stdout.reconfigure(encoding='utf-8')

from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
from backend.opportunity.init import bootstrap_wave2, shutdown_wave2
from backend.requirement.init import bootstrap_wave3, shutdown_wave3
from backend.proposal.init import bootstrap_wave4, shutdown_wave4
from backend.execution.init import bootstrap_wave5, shutdown_wave5
from backend.marketplace.init import bootstrap_wave6, shutdown_wave6

from backend.core.container import container
from backend.core.ai_router import ai_router
from backend.marketplace.connectors.rss_feed import RSSFeedConnector
from backend.marketplace.manager import MarketplaceIntegrationManager
from backend.opportunity.manager import OpportunityManager
from backend.requirement.manager import RequirementManager
from backend.requirement.models import AnalyzeRequirementRequestSchema
from backend.proposal.manager import ProposalManager
from backend.proposal.models import GenerateProposalRequestSchema
from backend.proposal.action_cards import action_card_generator
from backend.execution.manager import ExecutionManager
from backend.execution.models import CreateExecutionRequestSchema, ExecutionType


async def run_live_demo():
    print("\n" + "="*85)
    print("   AMMOS v2.0 LIVE END-TO-END DEMO: RSS -> REQUIREMENT -> OLLAMA PROPOSAL -> ACTION CARD -> EXECUTION")
    print("="*85 + "\n")

    # 1. Bootstrap Lifecycles
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    mkt_mgr = container.resolve(MarketplaceIntegrationManager)
    opp_mgr = container.resolve(OpportunityManager)
    req_mgr = container.resolve(RequirementManager)
    prop_mgr = container.resolve(ProposalManager)
    exec_mgr = container.resolve(ExecutionManager)

    # 2. RSS Connector Opportunity Discovery
    print("📡 STEP 1: Fetching Real Opportunity via RSS Feed Connector...")
    rss_connector = RSSFeedConnector()
    rss_leads = await rss_connector.fetch_opportunities()
    assert len(rss_leads) >= 1
    selected_lead = rss_leads[0]

    # Process & Ingest Lead
    opp_item = await mkt_mgr.process_and_ingest_opportunity(selected_lead)
    assert opp_item is not None

    print(f"   ✅ Opportunity Discovered & Ingested!")
    print(f"      • Opportunity ID : {opp_item.id}")
    print(f"      • Source         : {opp_item.source}")
    print(f"      • Provider       : {opp_item.provider}")
    print(f"      • Title          : {opp_item.title}")
    print(f"      • Budget         : ${opp_item.estimated_budget}")
    print(f"      • Priority Score : {opp_item.priority_score}/100\n")

    # 3. Requirement Analysis & WBS Generation
    print("🔍 STEP 2: Executing Requirement Analysis & WBS Task Breakdown...")
    req_analysis = await req_mgr.analyze_requirement(
        AnalyzeRequirementRequestSchema(
            input_type="OPPORTUNITY",
            content=opp_item.id,
            opportunity_id=opp_item.id
        )
    )

    print(f"   ✅ Requirement Analysis Complete!")
    print(f"      • Requirement ID : {req_analysis.id}")
    print(f"      • Complexity     : {req_analysis.complexity_score}/10")
    print(f"      • Risk Level     : {req_analysis.risk_level}")
    print(f"      • WBS Tasks ({len(req_analysis.wbs)}):")
    for task_name in req_analysis.wbs:
        print(f"        - {task_name}")
    print()

    # 4. Ollama AI Proposal Generation
    print("🤖 STEP 3: Generating Proposal with Local Ollama AI Reasoning Engine...")
    ai_provider = ai_router.get_provider()
    ai_summary = await ai_provider.generate_proposal(opp_item.title, opp_item.estimated_budget)

    prop_item = await prop_mgr.generate_proposal(
        GenerateProposalRequestSchema(
            opportunity_id=opp_item.id,
            requirement_id=req_analysis.id,
            client_id="demo_client_rss",
            title=f"Proposal for {opp_item.title}",
            target_budget=opp_item.estimated_budget
        )
    )

    print(f"   ✅ Proposal Generated!")
    print(f"      • Proposal ID   : {prop_item.id}")
    print(f"      • Target Price  : ${prop_item.document.pricing['final_price']}")
    print(f"      • Profit Margin : {prop_item.document.profit['margin_percent']}%")
    print(f"      • AI Executive Summary Preview:\n        \"{ai_summary[:200]}...\"\n")

    # 5. Action Card Generation
    print("💳 STEP 4: Generating Copy-Button-Ready Action Card for Platform Submission...")
    action_card = action_card_generator.generate_card(
        platform=opp_item.provider.upper(),
        job_url=opp_item.metadata.get("rss_link", "https://stackoverflow.com/jobs"),
        proposal_title=opp_item.title,
        proposal_text=prop_item.document.executive_summary,
        target_price=prop_item.document.pricing['final_price']
    )

    print(f"   ✅ Action Card Created!")
    print(f"      • Card ID         : {action_card.id}")
    print(f"      • Target Platform : {action_card.platform}")
    print(f"      • Submission URL  : {action_card.url}")
    print(f"      • Form Fields     : {action_card.fields}")
    print(f"      • Checklist Items :")
    for item in action_card.checklist:
        print(f"        [ ] {item}")
    print()

    # 6. Approve Proposal & Create Autonomous Execution Plan
    print("🚀 STEP 5: Approving Proposal & Creating Autonomous Execution Plan...")
    approved_prop = await prop_mgr.approve_proposal(prop_item.id)

    exec_record = await exec_mgr.create_execution(
        CreateExecutionRequestSchema(
            proposal_id=approved_prop.id,
            requirement_id=req_analysis.id,
            opportunity_id=opp_item.id,
            title=f"Execution for {opp_item.title}",
            execution_type=ExecutionType.PYTHON_AUTOMATION
        )
    )

    print(f"   ✅ Execution Plan Created!")
    print(f"      • Execution ID   : {exec_record.id}")
    print(f"      • State          : {exec_record.status}")
    print(f"      • Task Count     : {len(exec_record.plan.tasks)}\n")

    # 7. Start Autonomous Execution & Physical Artifact Generation
    print("⚙️ STEP 6: Running Autonomous Task Execution Pipeline...")
    completed_exec = await exec_mgr.start_execution(exec_record.id)

    print(f"   ✅ Execution Pipeline Completed!")
    print(f"      • Final Status   : {completed_exec.status}")
    print(f"      • Progress       : {completed_exec.progress_percent}%")
    print(f"      • Success Rate   : {completed_exec.overall_metrics['success_rate_percent']}%")
    print(f"      • Total Artifacts: {len(completed_exec.artifacts)}\n")

    # 8. Output Artifact Display
    print("="*85)
    print("   FINAL DEMO OUTPUT SUMMARY (PROPOSAL, ACTION CARD, AND ARTIFACTS)")
    print("="*85 + "\n")

    print(f"📌 1. GENERATED PROPOSAL SUMMARY (14 SECTIONS COMPLETE)")
    print(f"--------------------------------------------------------------------------------")
    print(f"Title           : {prop_item.title}")
    print(f"Executive Summary: {prop_item.document.executive_summary}")
    print(f"Final Price     : ${prop_item.document.pricing['final_price']} USD")
    print(f"Profit Margin   : {prop_item.document.profit['margin_percent']}%\n")

    print(f"📌 2. ACTION CARD (COPY-BUTTON-READY TEXT)")
    print(f"--------------------------------------------------------------------------------")
    print(action_card.copy_button_ready_text)
    print()

    print(f"📌 3. PRODUCED PHYSICAL ARTIFACTS LIST")
    print(f"--------------------------------------------------------------------------------")
    for idx, art in enumerate(completed_exec.artifacts, 1):
        print(f"  [{idx:02d}] Name: {art.name:<32} Type: {art.type.value:<8} Path: {art.file_path}")

    # Shutdown
    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()

    print("\n" + "="*85)
    print("   🎉 END-TO-END DEMO COMPLETED SUCCESSFULLY WITH REAL DATA & REAL ARTIFACTS!")
    print("="*85 + "\n")


if __name__ == "__main__":
    asyncio.run(run_live_demo())

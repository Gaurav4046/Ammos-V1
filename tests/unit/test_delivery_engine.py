"""
AI Money Machine OS (AMMOS) v2 - Autonomous Delivery Intelligence Unit Test Suite
Tests Delivery Orchestrator, Project Type Intelligence (16 Types), Work Packages, QA Audits, Artifacts,
Handover Packages, Change Requests, Bug Manager, Deployment Prep (Free vs Paid), Maintenance, and Delivery Service.
"""

import pytest
from backend.delivery.models import DeliveryStatus, ProjectType, CEODeliveryDecision
from backend.delivery.orchestrator import delivery_orchestrator_engine
from backend.delivery.project_type_intelligence import project_type_intelligence_engine
from backend.delivery.work_package_engine import work_package_engine
from backend.delivery.qa_engine import quality_assurance_engine
from backend.delivery.artifact_generator import artifact_generator_engine
from backend.delivery.handover_engine import client_handover_engine
from backend.delivery.change_request_engine import change_request_engine
from backend.delivery.bug_manager import bug_manager_engine
from backend.delivery.version_manager import version_manager_engine
from backend.delivery.deployment_prep import deployment_prep_engine
from backend.delivery.maintenance_intelligence import maintenance_intelligence_engine
from backend.delivery.post_delivery_learning import post_delivery_learning_engine
from backend.services.delivery_service import delivery_service


def setup_function():
    """Reset all delivery stores before each unit test."""
    delivery_orchestrator_engine.clear()
    work_package_engine.clear()
    quality_assurance_engine.clear()
    artifact_generator_engine.clear()
    client_handover_engine.clear()
    change_request_engine.clear()
    bug_manager_engine.clear()
    version_manager_engine.clear()
    deployment_prep_engine.clear()
    maintenance_intelligence_engine.clear()
    post_delivery_learning_engine.clear()


def test_delivery_orchestrator_lifecycle():
    """Verify delivery project creation and progress state machine."""
    prj = delivery_orchestrator_engine.create_project("Custom AI Chatbot", ProjectType.CHATBOT)
    assert prj.status == DeliveryStatus.PLANNED
    assert prj.progress_percent == 0.0

    success = delivery_orchestrator_engine.update_progress(prj.id, 50.0, DeliveryStatus.IN_PROGRESS)
    assert success is True

    prj_updated = delivery_orchestrator_engine.get_project(prj.id)
    assert prj_updated.progress_percent == 50.0
    assert prj_updated.status == DeliveryStatus.IN_PROGRESS


def test_project_type_intelligence_detection():
    """Verify project type detection across 16 categories."""
    p1 = project_type_intelligence_engine.detect_project_type("Multi-agent AI Assistant with LangChain", "Build autonomous agents")
    assert p1 == ProjectType.AI_AGENT

    p2 = project_type_intelligence_engine.detect_project_type("FastAPI Microservices API", "REST backend")
    assert p2 == ProjectType.API

    workflow = project_type_intelligence_engine.generate_delivery_workflow(ProjectType.AI_AGENT)
    assert len(workflow["milestones"]) >= 3


def test_work_package_decomposition():
    """Verify project decomposition into Epics, Features, and Tasks."""
    packages = work_package_engine.decompose_project("prj_test_01", "AI Delivery System", ProjectType.WEB_APP)
    assert len(packages) >= 4
    assert any(p.epic_name == "Epic 1: Core Foundation" for p in packages)


def test_quality_assurance_audit():
    """Verify automated QA verification audit and composite score."""
    audit = quality_assurance_engine.run_qa_audit(
        project_id="prj_test_01",
        code_quality_rating=96.0,
        architecture_rating=95.0,
        performance_rating=94.0,
        security_rating=98.0,
        doc_rating=95.0
    )
    assert audit.composite_qa_score >= 90.0
    assert audit.status == "PASSED"


def test_artifact_generator_bundle():
    """Verify auto-generation of README, deployment guides, and delivery checklist."""
    bundle = artifact_generator_engine.generate_artifact_bundle("prj_test_01", "SaaS Dashboard", ProjectType.WEB_APP)
    assert "SaaS Dashboard" in bundle.readme_md
    assert len(bundle.delivery_checklist) >= 3


def test_client_handover_package():
    """Verify client handover deliverables, credentials checklist, and warranty terms."""
    handover = client_handover_engine.generate_handover_package("prj_test_01", "SaaS Dashboard")
    assert len(handover.deliverables) >= 3
    assert len(handover.credentials_checklist) >= 3
    assert "14-Day" in handover.warranty_terms


def test_change_request_and_bug_management():
    """Verify change request tracking and bug resolution."""
    cr = change_request_engine.create_change_request("prj_test_01", "Add Dark Mode Theme", "UI update", cost_impact_usd=300.0)
    assert cr.status == "PENDING"
    change_request_engine.review_change_request(cr.id, approved=True)
    assert change_request_engine.list_change_requests("prj_test_01")[0].status == "APPROVED"

    bug = bug_manager_engine.report_bug("prj_test_01", "Token Refresh Expiry Issue", severity="HIGH")
    assert bug.status == "OPEN"
    bug_manager_engine.resolve_bug(bug.id, "Updated JWT secret expiry to 24h.")
    assert bug_manager_engine.list_bugs("prj_test_01")[0].status == "RESOLVED"


def test_deployment_prep_free_vs_paid():
    """Verify deployment preparation specs for free vs recommended paid hosting tiers."""
    spec = deployment_prep_engine.generate_deployment_spec("prj_test_01", target_platform="VERCEL")
    assert spec.free_option["cost_usd"] == 0.0
    assert spec.recommended_paid_option["cost_usd"] > 0.0


def test_post_delivery_learning_retrospective():
    """Verify retrospective metrics logging into Memory Layer."""
    log = post_delivery_learning_engine.record_post_delivery_retrospective("prj_test_01", estimated_hours=20.0, actual_hours=18.5, profit_usd=3500.0)
    assert log.actual_hours == 18.5
    assert len(log.reusable_components) >= 1


def test_delivery_service_end_to_end():
    """Verify full autonomous delivery service pipeline."""
    res = delivery_service.orchestrate_full_delivery("E2E Mobile Web App", ProjectType.WEB_APP)
    assert res["status"] in [s.value for s in DeliveryStatus]
    assert res["master_brain_decision"] in [d.value for d in CEODeliveryDecision]
    assert res["qa_audit"]["composite_qa_score"] > 80.0

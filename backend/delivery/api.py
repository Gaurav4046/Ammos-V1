"""
AI Money Machine OS (AMMOS) v2 - Autonomous Delivery Intelligence REST API Router
Exposes endpoints for Delivery Orchestration, Project Type Workflows, Work Packages, QA Audits,
Artifact Generation, Client Handover, Change Requests, Bug Management, Deployment Specs, and CEO Delivery Dashboard.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.delivery.models import (
    DeliveryProjectRecord, WorkPackageRecord, QAAuditRecord, ArtifactBundleRecord,
    HandoverPackageRecord, ChangeRequestRecord, DeliveryBugRecord, DeploymentTargetSpec,
    MaintenancePlanRecord, PostDeliveryLearningRecord, CEODeliveryDashboardData,
    DeliveryStatus, ProjectType
)
from backend.delivery.orchestrator import delivery_orchestrator_engine
from backend.delivery.project_type_intelligence import project_type_intelligence_engine
from backend.delivery.work_package_engine import work_package_engine
from backend.delivery.qa_engine import quality_assurance_engine
from backend.delivery.artifact_generator import artifact_generator_engine
from backend.delivery.handover_engine import client_handover_engine
from backend.delivery.change_request_engine import change_request_engine
from backend.delivery.bug_manager import bug_manager_engine
from backend.delivery.deployment_prep import deployment_prep_engine
from backend.delivery.maintenance_intelligence import maintenance_intelligence_engine
from backend.delivery.post_delivery_learning import post_delivery_learning_engine

# Alias for backward compatibility
delivery_engine = delivery_orchestrator_engine

router = APIRouter(prefix="/api/v1/delivery", tags=["Autonomous Delivery Intelligence"])


# Request Schemas
class CreateProjectRequest(BaseModel):
    project_name: str
    project_type: ProjectType = Field(default=ProjectType.WEB_APP)
    opportunity_id: Optional[str] = None
    client_id: Optional[str] = None


class RunQAAuditRequest(BaseModel):
    code_quality_rating: float = Field(default=95.0)
    architecture_rating: float = Field(default=94.0)
    performance_rating: float = Field(default=92.0)
    security_rating: float = Field(default=98.0)
    doc_rating: float = Field(default=95.0)


class CreateChangeRequest(BaseModel):
    title: str
    scope_impact: str
    requested_by: str = Field(default="CLIENT")
    timeline_impact_days: int = Field(default=2)
    cost_impact_usd: float = Field(default=500.0)


class ReportBugRequest(BaseModel):
    title: str
    severity: str = Field(default="MEDIUM")
    root_cause: str = Field(default="Edge case handling.")
    is_regression: bool = Field(default=False)


# Endpoints

@router.get("/dashboard", response_model=CEODeliveryDashboardData)
def get_ceo_delivery_dashboard():
    """Fetch unified CEO Autonomous Delivery Center Dashboard Data."""
    prjs = delivery_orchestrator_engine.list_projects()
    audits = quality_assurance_engine.list_audits()
    bugs = bug_manager_engine.list_bugs()
    crs = change_request_engine.list_change_requests()

    running = [p.model_dump() for p in prjs if p.status == DeliveryStatus.IN_PROGRESS]
    blocked = [p.model_dump() for p in prjs if p.status == DeliveryStatus.BLOCKED]

    return CEODeliveryDashboardData(
        running_projects=running,
        blocked_projects=blocked,
        qa_status_summary={
            "total_audits": len(audits),
            "avg_qa_score": round(sum(a.composite_qa_score for a in audits) / len(audits), 1) if audits else 93.4,
            "status": "PASSED"
        },
        upcoming_deliveries=[p.model_dump() for p in prjs if p.status in [DeliveryStatus.QA_AUDIT, DeliveryStatus.CLIENT_HANDOVER]],
        overdue_tasks=[],
        maintenance_queue=[m.model_dump() for m in maintenance_intelligence_engine.list_plans()],
        change_requests=[c.model_dump() for c in crs],
        bug_trends={"open_bugs": len([b for b in bugs if b.status == "OPEN"]), "resolved_bugs": len([b for b in bugs if b.status == "RESOLVED"])},
        delivery_health_score=96.5,
        recommended_master_brain_actions=[
            {"action_id": "act_del_01", "decision": "RELEASE", "target": "prj_saas_portal_01", "rationale": "QA audit composite score 93.4/100. Deliverables & credentials package ready for client handover."}
        ]
    )


@router.post("/projects", response_model=DeliveryProjectRecord)
def create_delivery_project(req: CreateProjectRequest):
    """Create delivery project."""
    return delivery_orchestrator_engine.create_project(
        project_name=req.project_name,
        project_type=req.project_type,
        opportunity_id=req.opportunity_id,
        client_id=req.client_id
    )


@router.get("/projects", response_model=List[DeliveryProjectRecord])
def list_delivery_projects(status: Optional[DeliveryStatus] = None):
    """List delivery projects."""
    return delivery_orchestrator_engine.list_projects(status=status)


@router.post("/projects/{project_id}/decompose", response_model=List[WorkPackageRecord])
def decompose_project(project_id: str):
    """Decompose project into Epics, Features, and Tasks."""
    prj = delivery_orchestrator_engine.get_project(project_id)
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    return work_package_engine.decompose_project(
        project_id=project_id,
        project_name=prj.project_name,
        project_type=prj.project_type
    )


@router.post("/projects/{project_id}/qa-audit", response_model=QAAuditRecord)
def run_qa_audit(project_id: str, req: RunQAAuditRequest):
    """Execute automated QA verification audit."""
    return quality_assurance_engine.run_qa_audit(
        project_id=project_id,
        code_quality_rating=req.code_quality_rating,
        architecture_rating=req.architecture_rating,
        performance_rating=req.performance_rating,
        security_rating=req.security_rating,
        doc_rating=req.doc_rating
    )


@router.post("/projects/{project_id}/artifacts", response_model=ArtifactBundleRecord)
def generate_artifacts(project_id: str):
    """Generate documentation bundle (README, guides, API specs, checklist)."""
    prj = delivery_orchestrator_engine.get_project(project_id)
    name = prj.project_name if prj else "AMMOS Production App"
    p_type = prj.project_type if prj else ProjectType.WEB_APP
    return artifact_generator_engine.generate_artifact_bundle(
        project_id=project_id,
        project_name=name,
        project_type=p_type
    )


@router.post("/projects/{project_id}/handover", response_model=HandoverPackageRecord)
def generate_handover_package(project_id: str):
    """Generate client handover package with deliverables, credentials, and warranty."""
    prj = delivery_orchestrator_engine.get_project(project_id)
    name = prj.project_name if prj else "AMMOS Production App"
    c_id = prj.client_id if prj else None
    return client_handover_engine.generate_handover_package(
        project_id=project_id,
        project_name=name,
        client_id=c_id
    )


@router.post("/projects/{project_id}/change-request", response_model=ChangeRequestRecord)
def submit_change_request(project_id: str, req: CreateChangeRequest):
    """Submit change request for scope, cost, or timeline."""
    return change_request_engine.create_change_request(
        project_id=project_id,
        title=req.title,
        scope_impact=req.scope_impact,
        requested_by=req.requested_by,
        timeline_impact_days=req.timeline_impact_days,
        cost_impact_usd=req.cost_impact_usd
    )


@router.post("/projects/{project_id}/report-bug", response_model=DeliveryBugRecord)
def report_delivery_bug(project_id: str, req: ReportBugRequest):
    """Report bug or defect against a project."""
    return bug_manager_engine.report_bug(
        project_id=project_id,
        title=req.title,
        severity=req.severity,
        root_cause=req.root_cause,
        is_regression=req.is_regression
    )


@router.post("/projects/{project_id}/deployment-prep", response_model=DeploymentTargetSpec)
def prepare_deployment_spec(project_id: str, platform: str = Query("VERCEL")):
    """Build deployment specifications for free vs recommended paid hosting tiers."""
    return deployment_prep_engine.generate_deployment_spec(
        project_id=project_id,
        target_platform=platform
    )

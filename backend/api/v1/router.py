"""
AI Money Machine OS (AMMOS) - Master V1 API Router
Version: 2.1 (WITH CAPABILITY DECISION ENGINE CDE v1.0)
Aggregates V1 HTTP API Controllers across all 12 Expansion Modules and the Capability Decision Engine (CDE).
"""

from fastapi import APIRouter
from backend.api.v1.auth import auth_router
from backend.api.v1.research import research_api_router
from backend.api.v1.opportunity import opportunity_api_router
from backend.api.v1.requirement import requirement_api_router
from backend.api.v1.proposal import proposal_api_router
from backend.api.v1.execution import execution_api_router
from backend.api.v1.quality import quality_api_router
from backend.api.v1.approval import agency_approval_api_router
from backend.api.v1.telegram_webhook import telegram_api_router
from backend.api.v1.upload_assistant import upload_api_router
from backend.api.v1.client_comm import comm_api_router
from backend.api.v1.portfolio import portfolio_api_router
from backend.api.v1.agency_learning import learning_api_router
from backend.api.v1.growth_intelligence import growth_api_router
from backend.api.v1.capability_engine import cde_api_router
from backend.api.v1.settings_api import settings_api_router
from backend.api.v1.subscriptions import subscriptions_api_router
from backend.api.v1.storage_api import storage_router
from backend.api.v1.repository_health_api import repo_health_router
from backend.api.v1.billing_api import billing_api_router
from backend.api.v1.webhooks import webhooks_api_router
from backend.api.v1.v1_opportunity import v1_opp_router
from backend.api.v1.v1_agents_api import v1_agents_router

v1_router = APIRouter(prefix="/api/v1")

# Mount Sub-Routers
v1_router.include_router(auth_router)
v1_router.include_router(settings_api_router)
v1_router.include_router(subscriptions_api_router)
v1_router.include_router(storage_router)
v1_router.include_router(repo_health_router)
v1_router.include_router(billing_api_router)
v1_router.include_router(webhooks_api_router)
v1_router.include_router(research_api_router)
v1_router.include_router(v1_opp_router)
v1_router.include_router(v1_agents_router)


v1_router.include_router(opportunity_api_router)
v1_router.include_router(requirement_api_router)
v1_router.include_router(proposal_api_router)
v1_router.include_router(execution_api_router)
v1_router.include_router(quality_api_router)
v1_router.include_router(agency_approval_api_router)
v1_router.include_router(telegram_api_router)
v1_router.include_router(upload_api_router)
v1_router.include_router(comm_api_router)
v1_router.include_router(portfolio_api_router)
v1_router.include_router(learning_api_router)
v1_router.include_router(growth_api_router)
v1_router.include_router(cde_api_router)




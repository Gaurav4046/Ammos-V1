"""
AI Money Machine OS (AMMOS) v2 - Capability Registry
Maintains permanent capability profiles and updates maturity metrics automatically upon project completion.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.capability.models import CapabilityProfile, LearningStatusEnum

logger = structlog.get_logger("ammos.capability.registry")


INITIAL_CAPABILITY_PROFILES = [
    # PROGRAMMING & DEV
    CapabilityProfile(
        capability_name="PYTHON", domain="PROGRAMMING", confidence_score=92.0,
        projects_completed=18, average_rating=4.95, revenue_generated_usd=34500.0,
        profit_generated_usd=31200.0, automation_pct=88.0, templates_available_count=8,
        ai_agents_available_count=2, reusable_workflows_count=6, reusable_prompts_count=14
    ),
    CapabilityProfile(
        capability_name="FASTAPI", domain="PROGRAMMING", confidence_score=90.0,
        projects_completed=14, average_rating=4.90, revenue_generated_usd=28000.0,
        profit_generated_usd=25200.0, automation_pct=90.0, templates_available_count=6,
        ai_agents_available_count=2, reusable_workflows_count=5, reusable_prompts_count=10
    ),
    CapabilityProfile(
        capability_name="REACT", domain="PROGRAMMING", confidence_score=88.0,
        projects_completed=12, average_rating=4.85, revenue_generated_usd=22500.0,
        profit_generated_usd=19800.0, automation_pct=85.0, templates_available_count=5,
        ai_agents_available_count=1, reusable_workflows_count=4, reusable_prompts_count=8
    ),
    CapabilityProfile(
        capability_name="NEXT.JS", domain="PROGRAMMING", confidence_score=90.0,
        projects_completed=15, average_rating=4.95, revenue_generated_usd=31000.0,
        profit_generated_usd=27900.0, automation_pct=88.0, templates_available_count=7,
        ai_agents_available_count=2, reusable_workflows_count=5, reusable_prompts_count=12
    ),

    # DESIGN & BRANDING
    CapabilityProfile(
        capability_name="LOGO_DESIGN", domain="DESIGN", confidence_score=95.0,
        projects_completed=24, average_rating=4.98, revenue_generated_usd=14200.0,
        profit_generated_usd=13100.0, automation_pct=92.0, templates_available_count=12,
        ai_agents_available_count=2, reusable_workflows_count=8, reusable_prompts_count=20
    ),
    CapabilityProfile(
        capability_name="BRANDING", domain="DESIGN", confidence_score=90.0,
        projects_completed=10, average_rating=4.90, revenue_generated_usd=16500.0,
        profit_generated_usd=14800.0, automation_pct=85.0, templates_available_count=4,
        ai_agents_available_count=1, reusable_workflows_count=3, reusable_prompts_count=9
    ),

    # ANALYTICS & DATA
    CapabilityProfile(
        capability_name="POWER_BI", domain="ANALYTICS", confidence_score=85.0,
        projects_completed=8, average_rating=4.80, revenue_generated_usd=12400.0,
        profit_generated_usd=10800.0, automation_pct=82.0, templates_available_count=3,
        ai_agents_available_count=1, reusable_workflows_count=3, reusable_prompts_count=6
    ),
    CapabilityProfile(
        capability_name="EXCEL", domain="ANALYTICS", confidence_score=94.0,
        projects_completed=20, average_rating=4.92, revenue_generated_usd=11800.0,
        profit_generated_usd=10900.0, automation_pct=90.0, templates_available_count=10,
        ai_agents_available_count=1, reusable_workflows_count=6, reusable_prompts_count=15
    ),

    # AUTOMATION & MARKETING
    CapabilityProfile(
        capability_name="AUTOMATION", domain="AUTOMATION", confidence_score=92.0,
        projects_completed=22, average_rating=4.96, revenue_generated_usd=41000.0,
        profit_generated_usd=37800.0, automation_pct=90.0, templates_available_count=9,
        ai_agents_available_count=3, reusable_workflows_count=7, reusable_prompts_count=18
    ),
    CapabilityProfile(
        capability_name="SEO", domain="MARKETING", confidence_score=86.0,
        projects_completed=9, average_rating=4.82, revenue_generated_usd=9800.0,
        profit_generated_usd=8700.0, automation_pct=88.0, templates_available_count=4,
        ai_agents_available_count=1, reusable_workflows_count=2, reusable_prompts_count=8
    ),
    CapabilityProfile(
        capability_name="MARKETING", domain="MARKETING", confidence_score=85.0,
        projects_completed=11, average_rating=4.80, revenue_generated_usd=15200.0,
        profit_generated_usd=13400.0, automation_pct=84.0, templates_available_count=3,
        ai_agents_available_count=1, reusable_workflows_count=3, reusable_prompts_count=7
    ),

    # SPECIALIZED MEDIA & 3D
    CapabilityProfile(
        capability_name="VIDEO_EDITING", domain="MEDIA", confidence_score=68.0,
        projects_completed=3, average_rating=4.50, revenue_generated_usd=3200.0,
        profit_generated_usd=2500.0, automation_pct=65.0, templates_available_count=1,
        ai_agents_available_count=0, reusable_workflows_count=1, reusable_prompts_count=3,
        learning_status=LearningStatusEnum.NEEDS_UPGRADE
    ),
    CapabilityProfile(
        capability_name="3D_MODELING", domain="3D_GRAPHICS", confidence_score=52.0,
        projects_completed=1, average_rating=4.20, revenue_generated_usd=1200.0,
        profit_generated_usd=800.0, automation_pct=45.0, templates_available_count=0,
        ai_agents_available_count=0, reusable_workflows_count=0, reusable_prompts_count=1,
        learning_status=LearningStatusEnum.LEARNING
    ),
]


class CapabilityRegistry:
    """Permanent Capability Profile Registry with automatic project feedback loop."""

    def __init__(self):
        self._profiles: Dict[str, CapabilityProfile] = {}
        for p in INITIAL_CAPABILITY_PROFILES:
            self._profiles[p.capability_name.upper()] = p

    def get_profile(self, capability_name: str) -> Optional[CapabilityProfile]:
        """Fetch permanent profile for a capability."""
        name_clean = capability_name.upper().replace(" ", "_").replace(".", "_")
        return self._profiles.get(name_clean)

    def get_all_profiles(self) -> List[CapabilityProfile]:
        """Return all registered capability profiles."""
        return list(self._profiles.values())

    def register_or_update_profile(self, profile: CapabilityProfile) -> CapabilityProfile:
        """Register a new capability profile or update existing profile."""
        key = profile.capability_name.upper().replace(" ", "_").replace(".", "_")
        self._profiles[key] = profile
        logger.info("Registered capability profile", name=key, confidence=profile.confidence_score)
        return profile

    def record_project_completion(
        self,
        capability_name: str,
        revenue_usd: float,
        profit_usd: float,
        client_rating: float = 5.0,
        templates_added: int = 1,
        prompts_added: int = 2,
        automation_increase_pct: float = 1.0
    ) -> CapabilityProfile:
        """Automatically evolve capability confidence, automation %, and asset counts upon project completion."""
        profile = self.get_profile(capability_name)
        now_iso = datetime.now(timezone.utc).isoformat()

        if not profile:
            # Create new capability profile if first time completed
            key = capability_name.upper().replace(" ", "_").replace(".", "_")
            profile = CapabilityProfile(
                capability_name=key,
                domain="GENERAL",
                confidence_score=75.0,
                projects_completed=1,
                average_rating=client_rating,
                revenue_generated_usd=revenue_usd,
                profit_generated_usd=profit_usd,
                automation_pct=75.0,
                templates_available_count=templates_added,
                reusable_prompts_count=prompts_added,
                last_used_at=now_iso
            )
            self._profiles[key] = profile
            logger.info("Created new capability profile upon project completion", name=key)
            return profile

        # Update metrics
        old_count = profile.projects_completed
        new_count = old_count + 1

        # Recalculate average rating
        profile.average_rating = round(((profile.average_rating * old_count) + client_rating) / new_count, 2)
        profile.projects_completed = new_count
        profile.revenue_generated_usd = round(profile.revenue_generated_usd + revenue_usd, 2)
        profile.profit_generated_usd = round(profile.profit_generated_usd + profit_usd, 2)

        # Increase confidence & automation level
        profile.confidence_score = min(99.0, round(profile.confidence_score + 0.8, 1))
        profile.automation_pct = min(98.0, round(profile.automation_pct + automation_increase_pct, 1))
        profile.templates_available_count += templates_added
        profile.reusable_prompts_count += prompts_added
        profile.reusable_workflows_count += 1
        profile.last_used_at = now_iso
        profile.learning_status = LearningStatusEnum.ACTIVE

        logger.info(
            "Evolved capability metrics upon project completion",
            name=profile.capability_name,
            new_confidence=profile.confidence_score,
            total_projects=new_count,
            total_profit=profile.profit_generated_usd
        )
        return profile


# Singleton Instance
capability_registry = CapabilityRegistry()

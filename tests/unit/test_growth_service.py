"""
Regression Test for GrowthIntelligenceService syntax and initialization.
"""

import pytest
from backend.services.growth_intelligence_service import GrowthIntelligenceService


def test_growth_service_instantiation():
    service = GrowthIntelligenceService(db_session=None)
    assert hasattr(service, "generate_growth_suggestions")

"""
Tests for the coach service's rule-based fallback path.

These don't hit the network -- they test the deterministic ranking
logic directly, which is what runs whenever no Gemini key is set.
"""

import pytest

from app.schemas.footprint import DietType, FootprintInput
from app.services.calculator import calculate_footprint
from app.services.coach import _rule_based_tips


def test_rule_based_tips_returns_at_most_three():
    data = FootprintInput(
        electricity_kwh_month=300, car_km_week=100, flights_per_year=2, diet_type=DietType.average
    )
    result = calculate_footprint(data)
    tips = _rule_based_tips(result)
    assert 1 <= len(tips) <= 3


def test_rule_based_tips_prioritizes_largest_category():
    data = FootprintInput(
        electricity_kwh_month=0, car_km_week=0, flights_per_year=10, diet_type=DietType.vegan
    )
    result = calculate_footprint(data)
    tips = _rule_based_tips(result)
    assert "flight" in tips[0].title.lower()


def test_rule_based_tips_have_savings_estimates():
    data = FootprintInput(
        electricity_kwh_month=300, car_km_week=100, flights_per_year=1, diet_type=DietType.meat_heavy
    )
    result = calculate_footprint(data)
    tips = _rule_based_tips(result)
    for tip in tips:
        assert tip.estimated_savings_kg_year is not None
        assert tip.estimated_savings_kg_year >= 0


@pytest.mark.asyncio
async def test_get_coaching_tips_falls_back_to_rules_when_no_api_key(monkeypatch):
    from app.core import config
    from app.services.coach import get_coaching_tips

    monkeypatch.setenv("GEMINI_API_KEY", "")
    config.get_settings.cache_clear()

    data = FootprintInput(
        electricity_kwh_month=300, car_km_week=100, flights_per_year=1, diet_type=DietType.average
    )
    result = calculate_footprint(data)
    response = await get_coaching_tips(result)

    assert response.source == "rules"
    assert len(response.tips) > 0

    config.get_settings.cache_clear()

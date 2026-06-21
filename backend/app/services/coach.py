"""
AI Coach service.

Calls Gemini to turn a calculated footprint breakdown into 2-3
personalized, actionable suggestions. This is the "smart dynamic
assistant" / "logical decision making" / "personalized insights"
piece of the challenge brief: the advice is generated FROM the
user's actual breakdown (their largest contributing category drives
the framing), not generic copy.

Falls back to a deterministic rule-based generator when no Gemini
API key is configured, so the feature is always demoable and the
app has no hard runtime dependency on an external API for core
functionality.
"""

import json
import logging

import httpx

from app.core.config import get_settings
from app.schemas.footprint import CoachResponse, CoachTip, FootprintResult

logger = logging.getLogger(__name__)

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-1.5-flash:generateContent"
)


def _build_prompt(result: FootprintResult) -> str:
    breakdown = result.breakdown
    return (
        "You are a carbon footprint coach. A user has the following annual "
        f"footprint breakdown in kg CO2e: electricity={breakdown.electricity_kg}, "
        f"transport={breakdown.transport_kg}, flights={breakdown.flights_kg}, "
        f"diet={breakdown.diet_kg}. Total={result.total_kg_co2_year} kg/year, "
        f"which is {result.comparison_to_global_average_pct}% of the global average.\n\n"
        "Give exactly 3 specific, practical, encouraging suggestions prioritized "
        "by their largest contributing category first. For each, estimate the "
        "potential kg CO2e/year savings as a number.\n\n"
        "Respond ONLY with valid JSON, no markdown fences, in this exact shape:\n"
        '{"tips": [{"title": "...", "detail": "...", '
        '"estimated_savings_kg_year": 123.4}]}'
    )


async def _call_gemini(prompt: str, api_key: str) -> list[CoachTip] | None:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                GEMINI_URL,
                params={"key": api_key},
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            response.raise_for_status()
            payload = response.json()
            text = payload["candidates"][0]["content"]["parts"][0]["text"]
            # Defensive: strip accidental markdown fences if the model adds them.
            text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            parsed = json.loads(text)
            return [CoachTip(**tip) for tip in parsed["tips"]]
    except (httpx.HTTPError, KeyError, ValueError, json.JSONDecodeError) as exc:
        logger.warning("Gemini call failed, falling back to rule-based tips: %s", exc)
        return None


def _rule_based_tips(result: FootprintResult) -> list[CoachTip]:
    """Deterministic fallback, ranked by which category contributes most."""
    breakdown = result.breakdown
    candidates = [
        (
            breakdown.flights_kg,
            CoachTip(
                title="Cut one return flight this year",
                detail="Flights are your single largest emitter per trip. Consider "
                "video conferencing for one trip, or combining two trips into one.",
                estimated_savings_kg_year=250.0,
            ),
        ),
        (
            breakdown.transport_kg,
            CoachTip(
                title="Replace some car trips with transit, biking, or walking",
                detail="Swapping just 2 short car trips a week for lower-carbon "
                "alternatives meaningfully reduces your transport footprint.",
                estimated_savings_kg_year=round(breakdown.transport_kg * 0.2, 1),
            ),
        ),
        (
            breakdown.electricity_kg,
            CoachTip(
                title="Shift toward a renewable electricity plan or reduce peak usage",
                detail="Many providers offer a green tariff at little to no extra cost; "
                "this alone can cut your electricity-related emissions substantially.",
                estimated_savings_kg_year=round(breakdown.electricity_kg * 0.3, 1),
            ),
        ),
        (
            breakdown.diet_kg,
            CoachTip(
                title="Try a few plant-forward meals each week",
                detail="Diet-related emissions scale with meat consumption. Two or "
                "three plant-based meals a week is a low-friction way to reduce this.",
                estimated_savings_kg_year=round(breakdown.diet_kg * 0.15, 1),
            ),
        ),
    ]
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return [tip for _, tip in candidates[:3]]


async def get_coaching_tips(result: FootprintResult) -> CoachResponse:
    settings = get_settings()

    if settings.ai_coach_enabled:
        tips = await _call_gemini(_build_prompt(result), settings.gemini_api_key)
        if tips:
            return CoachResponse(tips=tips, source="ai")

    return CoachResponse(tips=_rule_based_tips(result), source="rules")

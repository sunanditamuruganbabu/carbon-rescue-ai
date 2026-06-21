"""What-if simulator endpoint: compares two footprint scenarios."""

from fastapi import APIRouter, Request

from app.core.limiter import limiter
from app.schemas.footprint import WhatIfRequest, WhatIfResult
from app.services.calculator import calculate_footprint

router = APIRouter(tags=["simulator"])


@router.post("/simulate", response_model=WhatIfResult)
@limiter.limit("60/minute")
def simulate(request: Request, data: WhatIfRequest) -> WhatIfResult:
    """
    Compare a baseline scenario against an adjusted one.

    This is intentionally stateless (nothing is saved) since the
    simulator is for exploration, not record-keeping; the calculator's
    /entries endpoint is what persists a committed result.
    """
    baseline = calculate_footprint(data.baseline)
    adjusted = calculate_footprint(data.adjusted)
    delta = adjusted.total_kg_co2_year - baseline.total_kg_co2_year
    delta_pct = (
        round((delta / baseline.total_kg_co2_year) * 100, 1)
        if baseline.total_kg_co2_year > 0
        else 0.0
    )

    return WhatIfResult(
        baseline=baseline,
        adjusted=adjusted,
        delta_kg_co2_year=round(delta, 1),
        delta_pct=delta_pct,
    )

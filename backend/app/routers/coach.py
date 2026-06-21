"""AI coach endpoint. Rate limited since it may call an external paid API."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.core.session import get_session_id
from app.models.footprint import FootprintEntry
from app.schemas.footprint import CoachRequest, CoachResponse, DietType, FootprintInput
from app.services.calculator import calculate_footprint
from app.services.coach import get_coaching_tips

router = APIRouter(tags=["coach"])


@router.post("/coach", response_model=CoachResponse)
@limiter.limit("10/minute")
async def coach(
    request: Request,
    data: CoachRequest,
    db: Session = Depends(get_db),
    session_id: str = Depends(get_session_id),
) -> CoachResponse:
    """
    Generate personalized coaching tips.

    Accepts EITHER an existing entry_id (advice based on saved history)
    OR a raw footprint payload (advice on an unsaved draft) -- exactly
    one must be provided to avoid ambiguous intent.
    """
    if (data.entry_id is None) == (data.footprint is None):
        raise HTTPException(
            status_code=400,
            detail="Provide exactly one of entry_id or footprint, not both or neither.",
        )

    if data.entry_id is not None:
        entry = (
            db.query(FootprintEntry)
            .filter(FootprintEntry.id == data.entry_id, FootprintEntry.session_id == session_id)
            .first()
        )
        if entry is None:
            raise HTTPException(status_code=404, detail=f"Entry {data.entry_id} not found")
        footprint_input = FootprintInput(
            electricity_kwh_month=entry.electricity_kwh_month,
            car_km_week=entry.car_km_week,
            flights_per_year=entry.flights_per_year,
            diet_type=DietType(entry.diet_type),
        )
    else:
        footprint_input = data.footprint

    result = calculate_footprint(footprint_input)
    return await get_coaching_tips(result)

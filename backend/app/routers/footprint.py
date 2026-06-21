"""Calculator and history endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.core.session import get_session_id
from app.models.footprint import FootprintEntry
from app.schemas.footprint import FootprintEntryOut, FootprintInput, FootprintResult
from app.services.calculator import calculate_footprint

router = APIRouter(tags=["footprint"])


@router.post("/calculate", response_model=FootprintResult)
@limiter.limit("60/minute")
def calculate(request: Request, data: FootprintInput) -> FootprintResult:
    """Calculate a footprint without saving it (used for live preview)."""
    return calculate_footprint(data)


@router.post("/entries", response_model=FootprintEntryOut, status_code=201)
@limiter.limit("30/minute")
def save_entry(
    request: Request,
    data: FootprintInput,
    db: Session = Depends(get_db),
    session_id: str = Depends(get_session_id),
) -> FootprintEntry:
    """Calculate and persist an entry, for the History page."""
    result = calculate_footprint(data)
    entry = FootprintEntry(
        session_id=session_id,
        electricity_kwh_month=data.electricity_kwh_month,
        car_km_week=data.car_km_week,
        flights_per_year=data.flights_per_year,
        diet_type=data.diet_type.value,
        total_kg_co2_year=result.total_kg_co2_year,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/entries", response_model=list[FootprintEntryOut])
@limiter.limit("100/minute")
def list_entries(
    request: Request,
    db: Session = Depends(get_db),
    session_id: str = Depends(get_session_id),
) -> list[FootprintEntry]:
    """Return this client's saved entries, newest first, for History/progress charting."""
    return (
        db.query(FootprintEntry)
        .filter(FootprintEntry.session_id == session_id)
        .order_by(FootprintEntry.created_at.desc())
        .all()
    )


@router.get("/entries/{entry_id}", response_model=FootprintEntryOut)
@limiter.limit("100/minute")
def get_entry(
    request: Request,
    entry_id: int,
    db: Session = Depends(get_db),
    session_id: str = Depends(get_session_id),
) -> FootprintEntry:
    entry = (
        db.query(FootprintEntry)
        .filter(FootprintEntry.id == entry_id, FootprintEntry.session_id == session_id)
        .first()
    )
    if entry is None:
        # Same 404 whether the id doesn't exist at all or belongs to a
        # different session -- never reveal that an id exists for someone
        # else (a 403 here would leak that information).
        raise HTTPException(status_code=404, detail=f"Entry {entry_id} not found")
    return entry


@router.delete("/entries/{entry_id}", status_code=204)
@limiter.limit("30/minute")
def delete_entry(
    request: Request,
    entry_id: int,
    db: Session = Depends(get_db),
    session_id: str = Depends(get_session_id),
) -> None:
    entry = (
        db.query(FootprintEntry)
        .filter(FootprintEntry.id == entry_id, FootprintEntry.session_id == session_id)
        .first()
    )
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Entry {entry_id} not found")
    db.delete(entry)
    db.commit()

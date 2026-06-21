"""
ORM models.

Kept to a single table by design: every calculator submission is a
'FootprintEntry'. History is just a query over this table ordered by
creation time, and the what-if simulator reuses the same calculation
function without persisting anything (it's a preview, not a record).
This keeps the schema minimal while still satisfying calculator +
history + simulator from one source of truth.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class FootprintEntry(Base):
    __tablename__ = "footprint_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Opaque client-generated id (see app.core.session) used to scope
    # rows to the client that created them. Not a real user account --
    # just prevents one client from listing/reading/deleting another
    # client's entries by guessing ids.
    session_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)

    # Raw inputs, stored so history can be re-explained later if needed.
    electricity_kwh_month: Mapped[float] = mapped_column(Float, nullable=False)
    car_km_week: Mapped[float] = mapped_column(Float, nullable=False)
    flights_per_year: Mapped[int] = mapped_column(Integer, nullable=False)
    diet_type: Mapped[str] = mapped_column(String(20), nullable=False)

    # Derived result, stored so history doesn't need to recompute.
    total_kg_co2_year: Mapped[float] = mapped_column(Float, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

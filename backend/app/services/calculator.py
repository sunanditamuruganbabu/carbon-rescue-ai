"""
Carbon footprint calculation engine.

Emission factors are approximate global averages (kg CO2e per unit),
intentionally simple so the logic is auditable and explainable rather
than a black box. This is a deliberate design choice: a transparent,
slightly-simplified model that a user can sanity-check beats an
opaque "trust us" number for a tool whose whole point is awareness.

Sources informing the factor magnitudes (orders of magnitude, not
precise regional figures): IPCC AR6, EPA GHG equivalencies, IEA grid
intensity averages. Documented in README as an explicit assumption.
"""

from app.schemas.footprint import DietType, FootprintBreakdown, FootprintInput, FootprintResult

# kg CO2e per kWh, global average grid intensity
ELECTRICITY_FACTOR = 0.45

# kg CO2e per km, average passenger car
CAR_FACTOR = 0.171

# kg CO2e per return flight, blended short/long haul average
FLIGHT_FACTOR = 250.0

# kg CO2e per year, by diet pattern (diet-related footprint varies hugely
# by meat consumption; these are illustrative midpoints per published
# lifecycle-assessment ranges, not a precise individual measurement)
DIET_FACTORS_PER_YEAR: dict[DietType, float] = {
    DietType.meat_heavy: 3300.0,
    DietType.average: 2500.0,
    DietType.vegetarian: 1700.0,
    DietType.vegan: 1500.0,
}

# Global average annual personal footprint, used for the comparison metric
GLOBAL_AVERAGE_KG_CO2_YEAR = 4800.0


def calculate_footprint(data: FootprintInput) -> FootprintResult:
    electricity_kg = data.electricity_kwh_month * 12 * ELECTRICITY_FACTOR
    transport_kg = data.car_km_week * 52 * CAR_FACTOR
    flights_kg = data.flights_per_year * FLIGHT_FACTOR
    diet_kg = DIET_FACTORS_PER_YEAR[data.diet_type]

    total = electricity_kg + transport_kg + flights_kg + diet_kg

    return FootprintResult(
        total_kg_co2_year=round(total, 1),
        breakdown=FootprintBreakdown(
            electricity_kg=round(electricity_kg, 1),
            transport_kg=round(transport_kg, 1),
            flights_kg=round(flights_kg, 1),
            diet_kg=round(diet_kg, 1),
        ),
        comparison_to_global_average_pct=round(
            (total / GLOBAL_AVERAGE_KG_CO2_YEAR) * 100, 1
        ),
    )

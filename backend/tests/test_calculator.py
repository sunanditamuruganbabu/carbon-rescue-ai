"""
Unit tests for the calculation engine.

These test pure logic with no FastAPI/DB involved, so they're fast
and pin down the actual math, including edge cases like zero input
and the boundary of the validation range.
"""

import pytest
from pydantic import ValidationError

from app.schemas.footprint import DietType, FootprintInput
from app.services.calculator import (
    CAR_FACTOR,
    DIET_FACTORS_PER_YEAR,
    ELECTRICITY_FACTOR,
    FLIGHT_FACTOR,
    GLOBAL_AVERAGE_KG_CO2_YEAR,
    calculate_footprint,
)


def test_zero_input_gives_only_diet_emissions():
    data = FootprintInput(
        electricity_kwh_month=0, car_km_week=0, flights_per_year=0, diet_type=DietType.vegan
    )
    result = calculate_footprint(data)

    assert result.breakdown.electricity_kg == 0
    assert result.breakdown.transport_kg == 0
    assert result.breakdown.flights_kg == 0
    assert result.total_kg_co2_year == DIET_FACTORS_PER_YEAR[DietType.vegan]


def test_total_equals_sum_of_breakdown():
    data = FootprintInput(
        electricity_kwh_month=400, car_km_week=150, flights_per_year=2, diet_type=DietType.average
    )
    result = calculate_footprint(data)
    breakdown_sum = (
        result.breakdown.electricity_kg
        + result.breakdown.transport_kg
        + result.breakdown.flights_kg
        + result.breakdown.diet_kg
    )
    assert result.total_kg_co2_year == pytest.approx(breakdown_sum, abs=0.1)


def test_electricity_scales_linearly_with_factor():
    data = FootprintInput(
        electricity_kwh_month=100, car_km_week=0, flights_per_year=0, diet_type=DietType.vegan
    )
    result = calculate_footprint(data)
    expected = 100 * 12 * ELECTRICITY_FACTOR
    assert result.breakdown.electricity_kg == pytest.approx(expected, abs=0.1)


def test_car_travel_scales_linearly_with_factor():
    data = FootprintInput(
        electricity_kwh_month=0, car_km_week=200, flights_per_year=0, diet_type=DietType.vegan
    )
    result = calculate_footprint(data)
    expected = 200 * 52 * CAR_FACTOR
    assert result.breakdown.transport_kg == pytest.approx(expected, abs=0.1)


def test_flights_scale_linearly_with_factor():
    data = FootprintInput(
        electricity_kwh_month=0, car_km_week=0, flights_per_year=4, diet_type=DietType.vegan
    )
    result = calculate_footprint(data)
    assert result.breakdown.flights_kg == pytest.approx(4 * FLIGHT_FACTOR, abs=0.1)


def test_meat_heavy_diet_has_highest_diet_emissions():
    factors = DIET_FACTORS_PER_YEAR
    assert factors[DietType.meat_heavy] > factors[DietType.average]
    assert factors[DietType.average] > factors[DietType.vegetarian]
    assert factors[DietType.vegetarian] > factors[DietType.vegan]


def test_comparison_percentage_is_consistent_with_total():
    data = FootprintInput(
        electricity_kwh_month=300, car_km_week=100, flights_per_year=1, diet_type=DietType.average
    )
    result = calculate_footprint(data)
    # Recompute the percentage independently and check it matches.
    expected_pct = round((result.total_kg_co2_year / GLOBAL_AVERAGE_KG_CO2_YEAR) * 100, 1)
    assert result.comparison_to_global_average_pct == expected_pct


@pytest.mark.parametrize(
    "field,value",
    [
        ("electricity_kwh_month", -1),
        ("electricity_kwh_month", 10001),
        ("car_km_week", -1),
        ("car_km_week", 5001),
        ("flights_per_year", -1),
        ("flights_per_year", 101),
    ],
)
def test_out_of_range_inputs_are_rejected(field, value):
    base = {
        "electricity_kwh_month": 100,
        "car_km_week": 50,
        "flights_per_year": 1,
        "diet_type": "average",
    }
    base[field] = value
    with pytest.raises(ValidationError):
        FootprintInput(**base)


def test_invalid_diet_type_is_rejected():
    with pytest.raises(ValidationError):
        FootprintInput(
            electricity_kwh_month=100,
            car_km_week=50,
            flights_per_year=1,
            diet_type="carnivore_extreme",  # not a valid DietType
        )

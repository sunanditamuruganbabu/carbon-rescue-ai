"""Integration tests against the actual FastAPI routes."""


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_endpoint_returns_breakdown(client, sample_footprint_input):
    response = client.post("/api/calculate", json=sample_footprint_input)
    assert response.status_code == 200
    body = response.json()
    assert "total_kg_co2_year" in body
    assert "breakdown" in body
    assert body["total_kg_co2_year"] > 0


def test_calculate_rejects_invalid_input(client):
    bad_input = {
        "electricity_kwh_month": -50,
        "car_km_week": 100,
        "flights_per_year": 1,
        "diet_type": "average",
    }
    response = client.post("/api/calculate", json=bad_input)
    assert response.status_code == 422


def test_calculate_rejects_missing_fields(client):
    response = client.post("/api/calculate", json={"electricity_kwh_month": 100})
    assert response.status_code == 422


def test_save_and_retrieve_entry(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] is not None
    assert created["total_kg_co2_year"] > 0

    get_response = client.get(f"/api/entries/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == created["id"]


def test_list_entries_returns_array(client, sample_footprint_input):
    client.post("/api/entries", json=sample_footprint_input)
    response = client.get("/api/entries")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


def test_get_nonexistent_entry_returns_404(client):
    response = client.get("/api/entries/999999")
    assert response.status_code == 404


def test_delete_entry(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/entries/{entry_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/entries/{entry_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_entry_returns_404(client):
    response = client.delete("/api/entries/999999")
    assert response.status_code == 404


def test_simulate_returns_delta(client, sample_footprint_input):
    adjusted = {**sample_footprint_input, "car_km_week": 10}
    response = client.post(
        "/api/simulate", json={"baseline": sample_footprint_input, "adjusted": adjusted}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["delta_kg_co2_year"] < 0  # reducing car travel should lower emissions


def test_coach_requires_exactly_one_source(client, sample_footprint_input):
    response = client.post("/api/coach", json={})
    assert response.status_code == 400

    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]
    response = client.post(
        "/api/coach", json={"entry_id": entry_id, "footprint": sample_footprint_input}
    )
    assert response.status_code == 400


def test_coach_with_footprint_returns_tips(client, sample_footprint_input):
    response = client.post("/api/coach", json={"footprint": sample_footprint_input})
    assert response.status_code == 200
    body = response.json()
    assert len(body["tips"]) > 0
    assert body["source"] in ("ai", "rules")


def test_coach_with_entry_id_returns_tips(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]

    response = client.post("/api/coach", json={"entry_id": entry_id})
    assert response.status_code == 200
    assert len(response.json()["tips"]) > 0


def test_coach_with_nonexistent_entry_id_returns_404(client):
    response = client.post("/api/coach", json={"entry_id": 999999})
    assert response.status_code == 404

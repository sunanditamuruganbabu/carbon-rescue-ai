"""
Tests for the access-control and security-header fixes.

Covers: the X-Session-Id header is required, one session can't read
or delete another session's entries (the IDOR fix), and baseline
security headers are present on responses.
"""

from fastapi.testclient import TestClient

from app.main import app


def test_entries_require_session_header(client, sample_footprint_input):
    bare_client = TestClient(app)  # no X-Session-Id header
    response = bare_client.post("/api/entries", json=sample_footprint_input)
    assert response.status_code == 400


def test_session_cannot_read_another_sessions_entry(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]

    other_client = TestClient(app, headers={"X-Session-Id": "other-session-bbbbbbbb"})
    response = other_client.get(f"/api/entries/{entry_id}")
    assert response.status_code == 404


def test_session_cannot_delete_another_sessions_entry(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]

    other_client = TestClient(app, headers={"X-Session-Id": "other-session-cccccccc"})
    delete_response = other_client.delete(f"/api/entries/{entry_id}")
    assert delete_response.status_code == 404

    # Confirm it wasn't actually deleted -- the original owner can still see it.
    get_response = client.get(f"/api/entries/{entry_id}")
    assert get_response.status_code == 200


def test_session_cannot_list_another_sessions_entries(client, sample_footprint_input):
    client.post("/api/entries", json=sample_footprint_input)

    other_client = TestClient(app, headers={"X-Session-Id": "other-session-dddddddd"})
    response = other_client.get("/api/entries")
    assert response.status_code == 200
    assert response.json() == []


def test_coach_with_entry_id_from_another_session_returns_404(client, sample_footprint_input):
    create_response = client.post("/api/entries", json=sample_footprint_input)
    entry_id = create_response.json()["id"]

    other_client = TestClient(app, headers={"X-Session-Id": "other-session-eeeeeeee"})
    response = other_client.post("/api/coach", json={"entry_id": entry_id})
    assert response.status_code == 404


def test_security_headers_present(client):
    response = client.get("/api/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "strict-origin" in response.headers["referrer-policy"]

"""
Shared pytest fixtures.

Uses an isolated in-memory SQLite DB per test session and overrides
the get_db dependency so tests never touch the real carbon.db file.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app, headers={"X-Session-Id": "test-session-aaaaaaaa"})


@pytest.fixture
def sample_footprint_input():
    return {
        "electricity_kwh_month": 300,
        "car_km_week": 100,
        "flights_per_year": 1,
        "diet_type": "average",
    }

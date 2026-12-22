import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.models.search import Platform
from app.security.access import Principal, analyst
from app.security.limits import analysis_limit


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_search_profiles():
    response = client.post(
        "/api/v1/search/",
        json={
            "first_name": "Mario",
            "last_name": "Rossi",
            "location": "Padova",
            "country": "Italia",
            "authorized": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 3
    assert data["simulated"] is True


def test_unauthorized_search():
    response = client.post(
        "/api/v1/search/",
        json={
            "first_name": "Mario",
            "last_name": "Rossi",
            "authorized": False
        }
    )

    assert response.status_code == 403


def test_no_results():
    response = client.post(
        "/api/v1/search/",
        json={
            "first_name": "Luigi",
            "last_name": "Verdi",
            "authorized": True
        }
    )

    assert response.status_code == 200
    assert response.json()["total_results"] == 0


def test_invalid_input():
    response = client.post(
        "/api/v1/search/",
        json={
            "first_name": "",
            "last_name": "Rossi",
            "authorized": True,
        }
    )

    assert response.status_code == 422

def test_country_filter_excludes():
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "country": "Francia",
            "authorized": True
        }
    )

    assert response.status_code == 200
    assert response.json()["total_results"] == 0

def test_platform_filter():
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "platforms": ["youtube"],
            "authorized": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 1
    assert data["profiles"][0]["platform"] == "youtube"

def test_platform_filter_multiple():
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "platforms": ["instagram", "tiktok"],
            "authorized": True
        }
    )

    assert response.status_code == 200

    platforms = {profile["platform"] for profile in response.json()["profiles"]}
    assert platforms == {"instagram", "tiktok"}

def test_list_platforms():
    response = client.get("/api/v1/platforms")
    assert response.status_code == 200
    assert set(response.json()) == {platform.value for platform in Platform}

def test_list_providers():
    response = client.get("/api/v1/providers")
    assert response.status_code == 200
    platforms = {provider["platform"] for provider in response.json()}
    assert platforms == {"facebook", "instagram", "tiktok", "youtube"}


def test_analysis_pipeline():
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "location": "Padova",
            "authorized": True
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["raw_results"] == 3
    assert data["total_results"] == 3
    assert data["evidence_count"] == 3
    assert data["duplicates_removed"] == 0
    assert data["normalization_errors"] == 0

    evidence_ids = {
        item["evidence_id"]
        for item in data["evidences"]
    }

    for profile in data["profiles"]:
        assert profile["normalized"] is True
        assert profile["verified"] is False
        assert profile["evidence_id"] in evidence_ids


def test_verification_pipeline():
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "location": "Padova",
            "authorized": True
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["valid_evidences"] == 3
    assert data["invalid_evidences"] == 0
    assert data["review_required"] == 3
    assert data["average_quality_score"] == 100.0
    assert len(data["verification_reports"]) == 3

    for report in data["verification_reports"]:
        assert report["status"] == "valid"
        assert len(report["rules"]) == 4
    
    for profile in data["profiles"]:
        assert profile["verified"] is False

@pytest.fixture(autouse = True)
def isolate_persistence():
    session = MagicMock()
    session.flush = AsyncMock()
    session.begin = MagicMock(return_value = AsyncMock())

    async def override_get_db():
        yield session

    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[analyst] = lambda: Principal(
        user_id = "lab-user",
        username = "lab",
        role = "analyst",
        session_id = "lab-session",
    )
    analysis_limit.counts.clear()
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)
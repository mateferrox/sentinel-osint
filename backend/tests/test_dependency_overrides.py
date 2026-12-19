import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.search import (get_search_service, get_persistence_service)
from app.models.analysis import AnalysisResponse
from app.models.search import (Platform, SearchRequest, SocialProfile)

client = TestClient(app)

class FakeSearchService:

    def __init__(self):
        self.calls: list[SearchRequest] = []
    
    async def search(self, request: SearchRequest) -> AnalysisResponse:
        self.calls.append(request)

        return AnalysisResponse(
            search_id = "fake-search-id",
            status = "completed",
            total_results = 1,
            simulated = True,
            profiles = [
                SocialProfile(
                    platform = Platform.INSTAGRAM,
                    username = "fake_user",
                    display_name = "Fake User",
                    url = "https://example.com/fake",
                    country = "Italia",
                    source = "fake_service"
                )
            ]
        )


class FakePersistenceService:

    def __init__(self):
        self.saved: list[AnalysisResponse] = []

    async def save_analysis(self, analysis: AnalysisResponse) -> str:
        self.saved.append(analysis)
        return analysis.search_id


@pytest.fixture
def fake_persistence():
    return FakePersistenceService()


@pytest.fixture
def fake_service(fake_persistence):
    fake = FakeSearchService()
    app.dependency_overrides[get_search_service] = lambda: fake
    app.dependency_overrides[get_persistence_service] = lambda: fake_persistence

    yield fake

    app.dependency_overrides.clear()
    
def test_search_uses_fake_service(fake_service, fake_persistence):
    response = client.post(
        "/api/v1/search/",
        json = {
            "first_name": "Mario",
            "last_name": "Rossi",
            "authorized": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["search_id"] == "fake-search-id"
    assert data["profiles"][0]["username"] == "fake_user"
    assert len(fake_service.calls) == 1
    assert fake_service.calls[0].first_name == "Mario"
    assert len(fake_persistence.saved) == 1
    assert fake_persistence.saved[0].search_id == "fake-search-id"
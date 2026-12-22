import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.search import (get_search_service)
from app.db.models import AnalysisRecord
from app.db.session import get_db
from app.models.analysis import AnalysisResponse
from app.models.search import (Platform, SearchRequest, SocialProfile)
from app.security.access import Principal, analyst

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


@pytest.fixture
def fake_service():
    fake = FakeSearchService()
    session = MagicMock()
    session.flush = AsyncMock()
    session.begin = MagicMock(return_value = AsyncMock())

    async def override_get_db():
        yield session

    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_search_service] = lambda: fake
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[analyst] = lambda: Principal(
        user_id = "lab-user",
        username = "lab",
        role = "analyst",
        session_id = "lab-session",
    )

    yield fake, session

    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)


def test_search_uses_fake_service(fake_service):
    fake_service, session = fake_service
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
    assert any(
        isinstance(call.args[0], AnalysisRecord)
        for call in session.add.call_args_list
    )
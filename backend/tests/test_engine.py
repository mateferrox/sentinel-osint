import asyncio
from app.core.engine import ProviderEngine
from app.models.search import (SearchRequest, Platform, SocialProfile)
from app.providers.base import BaseProvider
from app.providers.registry import ProviderRegistry
from app.providers.lab import LabProvider

class FailingProvider(BaseProvider):

    @property
    def platform(self) -> Platform:
        return Platform.GITHUB
    
    async def search(self, request: SearchRequest) -> list[SocialProfile]:
        raise RuntimeError("Simulated provider failure")

def test_engine_execution():
    registry = ProviderRegistry()
    registry.register(LabProvider(Platform.FACEBOOK, delay = 0))
    registry.register(LabProvider(Platform.INSTAGRAM, delay = 0))

    engine = ProviderEngine(registry)

    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        location = "Padova",
        platforms = [
            Platform.FACEBOOK,
            Platform.INSTAGRAM
        ],
        authorized = True
    )
    
    profiles, reports = asyncio.run(engine.execute(request))
    assert len(profiles) == 2
    assert len(reports) == 2

    assert all(
        report.status == "completed"
        for report in reports
    )

def test_provider_timeout():
    registry = ProviderRegistry()
    registry.register(LabProvider(Platform.FACEBOOK, delay = 1))

    engine = ProviderEngine(registry, timeout = 0.01)
    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        platforms = [Platform.FACEBOOK],
        authorized = True
    )

    profiles, reports = asyncio.run(engine.execute(request))

    assert len(profiles) == 0
    assert reports[0].status == "timeout"


def test_unavailable_provider():
    registry = ProviderRegistry()
    engine = ProviderEngine(registry)

    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        platforms = [Platform.GITHUB],
        authorized = True
    )

    profiles, reports = asyncio.run(engine.execute(request))

    assert len(profiles) == 0
    assert reports[0].status == "unavailable"


def test_failing_provider_does_not_block_others():
    registry = ProviderRegistry()
    registry.register(LabProvider(Platform.FACEBOOK, delay = 0))
    registry.register(FailingProvider())

    engine = ProviderEngine(registry)

    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        location = "Padova",
        platforms = [Platform.FACEBOOK, Platform.GITHUB],
        authorized = True
    )

    profiles, reports = asyncio.run(engine.execute(request))

    statuses = {report.platform: report.status for report in reports}

    assert statuses[Platform.FACEBOOK] == "completed"
    assert statuses[Platform.GITHUB] == "failed"
    assert len(profiles) == 1
    assert profiles[0].platform == Platform.FACEBOOK
import asyncio
from app.models.search import (SearchRequest, Platform)
from app.providers.lab import LabProvider

def test_instagram_provider():
    provider = LabProvider(platform = Platform.INSTAGRAM, delay = 0)
    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        location = "Padova",
        authorized = True
    )

    results = asyncio.run(provider.search(request))

    assert len(results) == 1
    assert results[0].platform == Platform.INSTAGRAM
    assert results[0].verified is False

def test_homonyms():
    provider = LabProvider(platform = Platform.INSTAGRAM, delay = 0)
    request = SearchRequest(
        first_name = "Mario",
        last_name = "Rossi",
        authorized = True
    )

    results = asyncio.run(provider.search(request))
    assert len(results) == 2
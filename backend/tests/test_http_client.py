import asyncio
import httpx
import pytest
import time
from app.core.http_client import HttpClient
from app.core.rate_limiter import RateLimiter

def test_http_success():
    
    def handler(request):
        return httpx.Response(200, json = {
            "id": 1,
            "title": "Sentinel Test"
        })
    
    transport = httpx.MockTransport(handler)
    client = HttpClient(transport = transport)

    result = asyncio.run(client.get_demo_post(1))
    assert result["id"] == 1
    assert result["title"] == "Sentinel Test"


def test_http_error():
    def handler(request):
        return httpx.Response(503, json = {
            "error": "Unavailable"
        })
    
    transport = httpx.MockTransport(handler)
    client = HttpClient(transport = transport)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(client.get_demo_post(1))

def test_rate_limiter_spaces_requests():
    timestamps = []

    def handler(request):
        timestamps.append(time.perf_counter())
        return httpx.Response(200, json = {"id": 1})

    client = HttpClient(
        transport = httpx.MockTransport(handler),
        rate_limiter = RateLimiter(min_interval = 0.2)
    )

    async def run():
        await asyncio.gather(
            client.get_demo_post(1),
            client.get_demo_post(2),
            client.get_demo_post(3),
        )
    asyncio.run(run())

    gaps = [later - earlier for earlier, later in zip(timestamps, timestamps[1:])]

    assert len(timestamps) == 3
    assert all(gap >= 0.18 for gap in gaps)
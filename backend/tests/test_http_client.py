import asyncio
import httpx
import pytest
from app.core.http_client import HttpClient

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
import asyncio
import json
import httpx
from app.core.http_client import HttpClient

async def main():
    client = HttpClient()

    try:
        result = await client.get_demo_post(1)
        
        print(json.dumps(result, indent = 4, ensure_ascii = False))
    
    except httpx.TimeoutException:
        print("Request timeout")

    except httpx.HTTPStatusError as error:
        print(f"HTTP error: " f"{error.response.status_code}")
    
    except httpx.RequestError:
        print("Network error")

if __name__ == "__main__":
    asyncio.run(main())

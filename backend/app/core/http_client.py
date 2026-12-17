import httpx
from app.core.rate_limiter import RateLimiter

class HttpClient:

    BASE_URL = "https://jsonplaceholder.typicode.com"

    def __init__(
            self,
            timeout: float = 10.0,
            transport: httpx.AsyncBaseTransport | None = None,
            rate_limiter: RateLimiter | None = None
        ):
        self.timeout = timeout
        self.transport = transport
        self.rate_limiter = rate_limiter
    
    async def get_demo_post(self, post_id: int = 1) -> dict:
        if post_id < 1:
            raise ValueError("Invalid post ID")
    
        if self.rate_limiter:
            await self.rate_limiter.wait()
        
        async with httpx.AsyncClient(
            base_url = self.BASE_URL,
            timeout = self.timeout,
            transport = self.transport,
            follow_redirects = False
        ) as client:
            response = await client.get(f"/posts/{post_id}")
            response.raise_for_status()

            return response.json()
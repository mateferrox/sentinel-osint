import asyncio
import time


class RateLimiter:

    def __init__(self, min_interval: float):
        self.min_interval = min_interval
        self._lock = asyncio.Lock()
        self._last_call = float("-inf")

    async def wait(self) -> None:
        async with self._lock:
            elapsed = time.monotonic() - self._last_call
            remaining = self.min_interval - elapsed

            if remaining > 0:
                await asyncio.sleep(remaining)

            self._last_call = time.monotonic()
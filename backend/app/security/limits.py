from collections import defaultdict
from threading import Lock
from time import monotonic
from fastapi import HTTPException


class FixedWindow:
    """
    Bounded, process-local limiter. Run one worker during the lab.
    """
    def __init__(self, maximum: int, seconds: int, capacity: int = 10000):
        self.maximum = maximum
        self.seconds = seconds
        self.capacity = capacity
        self.window = -1
        self.counts: dict[str, int] = defaultdict(int)
        self.lock = Lock()
    

    def check(self, key: str) -> None:
        now = monotonic()
        window = int(now // self.seconds)
        with self.lock:
            if window != self.window:
                self.counts.clear()
                self.window = window
            
            if (key not in self.counts and len(self.counts) >= self.capacity or self.counts.get(key, 0) >= self.maximum):
                retry = max(1, int((window + 1) * self.seconds - now) + 1)
                raise HTTPException(429, "Too many requests", headers = {"Retry-After": str(retry)})
            
            self.counts[key] += 1
    

login_limit = FixedWindow(5, 60)
analysis_limit = FixedWindow(10, 60)
ai_limit = FixedWindow(3, 60)

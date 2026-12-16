import asyncio
import logging
import time

from app.models.search import (SearchRequest, SocialProfile, ProviderReport)
from app.providers.base import BaseProvider
from app.providers.registry import ProviderRegistry

logger = logging.getLogger(__name__)

class ProviderEngine:

    def __init__(self, registry: ProviderRegistry, timeout: float = 5.0, max_concurrency: int = 3):
        self.registry = registry
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(max_concurrency)
    
    async def _execute_provider(self, provider: BaseProvider, request: SearchRequest) -> tuple[list[SocialProfile], ProviderReport]:
        start = time.perf_counter()
        profiles = []
        status = "completed"
        error = None

        try:
            async with self.semaphore:
                profiles = await asyncio.wait_for(provider.search(request), timeout = self.timeout)
        except TimeoutError:
            status = "timeout"
            error = "Provider timeout"
        
        except Exception:
            logger.exception("Provider %s failed", provider.platform.value)
            status = "failed"
            error = "Provider execution failed"
        
        duration = (time.perf_counter() - start) * 1000
        report = ProviderReport(platform = provider.platform, status = status, total_results = len(profiles), duration_ms = round(duration, 2), error = error)

        return profiles, report
    
    async def execute(self, request: SearchRequest) -> tuple[list[SocialProfile], list[ProviderReport]]:
        if not request.authorized:
            raise PermissionError("Analysis authorization required")
        
        tasks = []
        reports = []

        for platform in dict.fromkeys(request.platforms):
            provider = self.registry.get(platform)

            if provider is None:
                reports.append(
                    ProviderReport(platform = platform, status = "unavailable", error = "Provider not registered")
                )
                continue
            
            tasks.append(
                self._execute_provider(provider, request)
            )

        results = await asyncio.gather(*tasks)
        profiles = []

        for provider_profiles, report in results:
            profiles.extend(provider_profiles)
            reports.append(report)

        return profiles, reports
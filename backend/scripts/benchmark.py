import asyncio
import time
from app.core.engine import ProviderEngine
from app.models.search import SearchRequest
from app.providers.registry import create_default_registry

REQUEST = SearchRequest(
    first_name = "Mario",
    last_name = "Rossi",
    authorized = True
)

async def run_sequential(registry) -> list:
    profiles = []

    for provider in registry.get_all():
        profiles.extend(await provider.search(REQUEST))
    
    return profiles

async def run_concurrent(registry) -> list:
    results = await asyncio.gather(
        *(provider.search(REQUEST) for provider in registry.get_all())
    )

    return [profile for result in results for profile in result]

async def main():
    registry = create_default_registry()
    start = time.perf_counter()
    sequential = await run_sequential(registry)
    sequential_time = time.perf_counter() - start

    start = time.perf_counter()
    concurrent = await run_concurrent(registry)
    concurrent_time = time.perf_counter() - start

    engine = ProviderEngine(registry, timeout = 5.0, max_concurrency = 3)
    start = time.perf_counter()
    engine_profiles, _ = await engine.execute(REQUEST)
    engine_time = time.perf_counter() - start

    print(f"Sequenziale: {sequential_time:.2f}s ({len(sequential)} profili)")
    print(f"Concorrente: {concurrent_time:.2f}s ({len(concurrent)} profili)")
    print(f"Engine (3): {engine_time:.2f}s ({len(engine_profiles)} profili)")
    print(f"Speedup: {sequential_time / concurrent_time:.1f}x")

asyncio.run(main())
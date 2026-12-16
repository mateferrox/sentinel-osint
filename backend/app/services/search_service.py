import time
from uuid import uuid4
from app.models.search import (SearchRequest, SearchResponse)
from app.core.engine import ProviderEngine

class SearchService:
    
    def __init__(self, engine: ProviderEngine):
        self.engine = engine
    
    async def search(self, request: SearchRequest) -> SearchResponse:
        if not request.authorized:
            raise PermissionError("Analysis authorization required")
        
        start = time.perf_counter()
        profiles, reports = await self.engine.execute(request)

        completed = sum(report.status == "completed" for report in reports)

        if completed == len(reports) and reports:
            status = "completed"
        
        elif completed > 0:
            status = "partial"
        
        else:
            status = "failed"
        
        duration = (time.perf_counter() - start) * 1000
        
        return SearchResponse(
            search_id = str(uuid4()),
            status = status,
            total_results = len(profiles),
            simulated = True,
            profiles = profiles,
            duration_ms = round(duration, 2),
            providers = reports
        )
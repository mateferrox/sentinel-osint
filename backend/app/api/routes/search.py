from fastapi import APIRouter, HTTPException, Depends
from app.models.search import SearchRequest
from app.models.analysis import AnalysisResponse
from app.providers.registry import (create_default_registry)
from app.core.engine import ProviderEngine
from app.services.search_service import SearchService

router = APIRouter(prefix = "/search", tags = ["OSINT Search"])

def get_search_service() -> SearchService:
    registry = create_default_registry()
    engine = ProviderEngine(registry = registry, timeout = 5.0, max_concurrency = 3)
    
    return SearchService(engine)

@router.post("/", response_model = AnalysisResponse)
async def search_profiles(request: SearchRequest,service: SearchService = Depends(get_search_service)):

    try:
        return await service.search(request)

    except PermissionError as error:

        raise HTTPException(status_code=403, detail=str(error)) from error


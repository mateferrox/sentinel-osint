from fastapi import APIRouter, HTTPException, Depends
from app.models.search import SearchRequest
from app.models.analysis import AnalysisResponse
from app.providers.registry import (create_default_registry)
from app.core.engine import ProviderEngine
from app.services.search_service import SearchService
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from app.db.session import get_db
from app.services.persistence_service import (PersistenceService)

router = APIRouter(prefix = "/search", tags = ["OSINT Search"])

def get_search_service() -> SearchService:
    registry = create_default_registry()
    engine = ProviderEngine(registry = registry, timeout = 5.0, max_concurrency = 3)
    
    return SearchService(engine)

def get_persistence_service(db: AsyncSession = Depends(get_db)) -> PersistenceService:
    return PersistenceService(db)

@router.post("/", response_model = AnalysisResponse)
async def search_profiles(
    request: SearchRequest,
    service: SearchService = Depends(get_search_service),
    persistence: PersistenceService = Depends(get_persistence_service)
):
    try:
        analysis = await service.search(request)

    except PermissionError as exc:
        raise HTTPException(status_code = 403, detail = str(exc)) from exc

    try:
        await persistence.save_analysis(analysis)

    except SQLAlchemyError as exc:
        raise HTTPException(status_code = 503, detail = "Analysis persistence unavailable") from exc
    
    except ValueError as exc:
        raise HTTPException(status_code = 422, detail = "Unsupported analysis data") from exc
    
    return analysis


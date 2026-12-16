from fastapi import APIRouter, HTTPException
from app.models.search import (SearchRequest, SearchResponse, Platform)
from app.services.search_service import SearchService

router = APIRouter(prefix = "/search", tags = ["OSINT Search"])

search_service = SearchService()

@router.post("/", response_model = SearchResponse)
async def search_profiles(request: SearchRequest):
    try:
        return await search_service.search(request)
    
    except PermissionError as error:
        raise HTTPException(status_code = 403, detail = str(error)) from error


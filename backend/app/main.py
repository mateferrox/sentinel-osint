from fastapi import FastAPI
from app.api.routes.search import router as search_router
from app.api.routes.platforms import router as platforms_router
from app.api.routes.providers import router as providers_router
from app.api.routes.analyses import router as analyses_router
from app.api.routes.intelligence import (router as intelligence_router)
from app.api.routes.graph import router as graph_router

app = FastAPI(
    title="Sentinel OSINT API",
    description="Digital Footprint Intelligence Platform",
    version="0.1.0"
)

app.include_router(search_router, prefix = "/api/v1")
app.include_router(platforms_router, prefix = "/api/v1")
app.include_router(providers_router, prefix = "/api/v1")
app.include_router(analyses_router, prefix = "/api/v1")
app.include_router(intelligence_router, prefix = "/api/v1")
app.include_router(graph_router, prefix = "/api/v1")

@app.get("/")
async def root():
    return {
        "application": "Sentinel OSINT",
        "version": "0.1.0",
        "status": "online"
    }

@app.get("/health")
async def healt_check():
    return {
        "status": "healthy"
    }
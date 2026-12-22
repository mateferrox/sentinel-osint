from fastapi import FastAPI
from app.api.routes.platforms import router as platforms_router
from app.api.routes.providers import router as providers_router
from app.api.routes.auth import router as auth_router
from app.api.routes.secure import router as secure_router
from app.deployment_checks import router as deployment_router

app = FastAPI(
    title="Sentinel OSINT API",
    description="Digital Footprint Intelligence Platform",
    version="0.1.0"
)

app.include_router(platforms_router, prefix = "/api/v1")
app.include_router(providers_router, prefix = "/api/v1")
app.include_router(auth_router, prefix = "/api/v1")
app.include_router(secure_router, prefix = "/api/v1")
app.include_router(deployment_router)


@app.get("/")
async def root():
    return {"application": "Sentinel OSINT", "version": "0.1.0", "status": "online"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

import asyncio
import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import select, text

from app.db.session import AsyncSessionLocal
from app.security.models import UserRecord

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/ready", include_in_schema=False)
async def ready():
    try:
        async with asyncio.timeout(3):
            async with AsyncSessionLocal() as db:
                await db.execute(text("SELECT 1"))
                await db.execute(select(UserRecord.id).limit(1))
    except Exception:
        logger.warning("Readiness check failed")
        return JSONResponse({"status": "not_ready"}, status_code=503, headers={"Cache-Control": "no-store"})
    return JSONResponse({"status": "ready"}, headers={"Cache-Control": "no-store"})
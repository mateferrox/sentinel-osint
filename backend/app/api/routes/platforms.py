from fastapi import APIRouter, HTTPException
from app.models.search import Platform

router = APIRouter(prefix = "/platforms", tags = ["OSINT Platforms"])

@router.get("")
async def get_all_platforms():
    return [platform.value for platform in Platform]
        
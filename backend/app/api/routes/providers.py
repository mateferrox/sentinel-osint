from fastapi import APIRouter
from app.providers.registry import create_default_registry

router = APIRouter(prefix = "/providers", tags = ["OSINT Providers"])

@router.get("")
async def get_all_providers():
    registry = create_default_registry()

    return [
        {
            "name": type(provider).__name__,
            "platform": provider.platform.value
        }
        for provider in registry.get_all()
    ]
        
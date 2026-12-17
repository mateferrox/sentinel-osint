from app.models.search import Platform
from app.providers.base import BaseProvider
from app.providers.facebook import FacebookProvider
from app.providers.instagram import InstagramProvider
from app.providers.tiktok import TikTokProvider
from app.providers.youtube import YouTubeProvider

class ProviderRegistry:

    def __init__(self):
        self._providers: dict[Platform, BaseProvider] = {}
    
    def register(self, provider: BaseProvider) -> None:
        self._providers[provider.platform] = provider
    
    def get(self, platform: Platform) -> BaseProvider | None:
        return self._providers.get(platform)
    
    def get_all(self) -> list[BaseProvider]:
        return list(self._providers.values())
    
def create_default_registry() -> ProviderRegistry:
    registry = ProviderRegistry()

    registry.register(FacebookProvider())
    registry.register(InstagramProvider())
    registry.register(TikTokProvider())
    registry.register(YouTubeProvider())

    return registry
    

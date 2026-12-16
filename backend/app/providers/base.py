from abc import ABC, abstractmethod

from app.models.search import (
    Platform,
    SearchRequest,
    SocialProfile
)

class BaseProvider(ABC):
    
    @property
    @abstractmethod
    def platform(self) -> Platform:
        pass

    @abstractmethod
    async def search(self, request: SearchRequest) -> list[SocialProfile]:
        pass
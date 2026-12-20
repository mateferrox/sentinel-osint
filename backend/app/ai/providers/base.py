from abc import ABC, abstractmethod
from app.models.intelligence import (AIProviderResult)
from app.ai.context_builder import (IntelligenceContext)


class AIProviderError(RuntimeError):
    pass

class BaseAIProvider(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def generate(self, context: IntelligenceContext) -> AIProviderResult:
        pass
from app.core.ai_config import (get_ai_settings)
from app.ai.providers.base import (BaseAIProvider)
from app.ai.providers.mock_provider import (MockAIProvider)
from app.ai.providers.openai_provider import (OpenAIProvider)


def create_ai_provider() -> BaseAIProvider:
    settings = get_ai_settings()

    if settings.ai_provider == "mock":
        return MockAIProvider()

    if settings.ai_provider == "openai":
        return OpenAIProvider(settings)
    
    raise ValueError("Unsupported AI provider")
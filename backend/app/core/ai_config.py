from functools import lru_cache
from typing import Literal
from pydantic import Field, SecretStr
from pydantic_settings import (BaseSettings, SettingsConfigDict)


class AISettings(BaseSettings):

    ai_provider: Literal["mock", "openai"] = "mock"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"

    ai_max_output_tokens: int = Field(default = 2000, ge = 256, le = 8000)
    ai_max_context_chars: int = Field(default = 16000, ge = 1000, le = 100000)
    ai_max_evidences: int = Field(default = 20, ge = 1, le = 100)
    ai_timeout_seconds: float = Field(default = 45, gt = 0, le = 120)
    
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore"
    )



@lru_cache
def get_ai_settings() -> AISettings:
    return AISettings()
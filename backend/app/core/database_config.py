from functools import lru_cache
from pydantic import Field
from pydantic_settings import (BaseSettings, SettingsConfigDict)

class DatabaseSettings(BaseSettings):
    database_url: str
    database_echo: bool = False
    database_pool_size: int = Field(default = 5, ge = 1)
    database_max_overflow: int = Field(default = 10, ge = 0)

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore"
    )

@lru_cache
def get_database_settings() -> DatabaseSettings:
    return DatabaseSettings()
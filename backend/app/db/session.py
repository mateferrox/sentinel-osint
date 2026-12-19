from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker, create_async_engine)
from app.core.database_config import (get_database_settings)

settings = get_database_settings()

engine = create_async_engine(
    settings.database_url,
    echo = settings.database_echo,
    pool_size = settings.database_pool_size,
    max_overflow = settings.database_max_overflow,
    pool_pre_ping = True
)

AsyncSessionLocal = async_sessionmaker(
    bind = engine,
    class_ = AsyncSession,
    expire_on_commit = False,
    autoflush = False
)

async def get_db() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session
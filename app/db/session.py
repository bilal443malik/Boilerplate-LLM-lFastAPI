from collections.abc import AsyncGenerator

from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings


settings = get_settings()
try:
    engine = create_async_engine(settings.database_url, future=True, pool_pre_ping=True)
except InvalidRequestError as exc:
    raise RuntimeError(
        "Failed to initialize the async database engine. "
        "Check DATABASE_URL and ensure it uses an async driver such as "
        "'postgresql+asyncpg://...'."
    ) from exc

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from src.core.config import settings

# For async operations (runtime)
async_database_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")

# Create async engine with optimized settings
engine = create_async_engine(
    async_database_url,
    echo=settings.debug,
    poolclass=NullPool if settings.environment == "test" else None,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

async def get_session() -> AsyncSession:
    """Get database session - used by dependency injection"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
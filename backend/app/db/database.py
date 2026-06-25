"""异步数据库连接与请求 Session。

作用：创建 AsyncEngine，并为每个请求提供独立 AsyncSession。
设计原因：异步数据库访问不会阻塞整个 FastAPI 服务。
交互模块：config、Repositories、API Dependencies 和 main.py。
"""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings

settings = get_settings()
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
)
AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """创建请求级 Session，请求结束后自动关闭。"""

    async with AsyncSessionFactory() as session:
        yield session


async def close_database() -> None:
    """应用关闭时释放数据库连接池。"""

    await engine.dispose()


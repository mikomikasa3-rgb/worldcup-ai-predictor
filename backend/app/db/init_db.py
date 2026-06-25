"""数据库初始化命令。

作用：根据 SQLAlchemy Models 在 PostgreSQL 中创建尚不存在的数据表。
设计原因：在 Alembic 迁移正式加入部署流程前，学生可以用一条命令启动本地库。
交互模块：Base.metadata、全部 Models 和 AsyncEngine。

运行：
    python -m app.db.init_db
"""

import asyncio

import app.models  # noqa: F401  注册全部数据表到 Base.metadata
from app.db.base import Base
from app.db.database import engine


async def create_tables() -> None:
    """创建不存在的数据表，不删除已有数据。"""

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(create_tables())


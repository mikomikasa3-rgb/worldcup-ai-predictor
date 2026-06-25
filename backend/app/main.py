"""FastAPI 应用入口。

作用：创建应用、配置 CORS、注册路由和健康检查。
设计原因：保持入口文件简洁，业务逻辑全部放在独立模块。
交互模块：core.config、db.database 和 api.router。
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.db.database import close_database
from app.schemas.common import HealthResponse

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """管理应用生命周期；关闭时释放数据库连接池。"""

    yield
    await close_database()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="2026 世界杯实时数据与自动比分预测 REST API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """无需数据库即可验证后端进程是否正常。"""

    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
    )


"""总路由。

作用：集中注册所有 REST API。
设计原因：main.py 只负责应用级配置，不需要知道每个端点细节。
交互模块：teams、matches、standings、knockout、predictions 和 sync。
"""

from fastapi import APIRouter

from app.api import knockout, matches, predictions, standings, sync, teams

api_router = APIRouter()
api_router.include_router(teams.router)
api_router.include_router(matches.router)
api_router.include_router(standings.router)
api_router.include_router(knockout.router)
api_router.include_router(predictions.router)
api_router.include_router(sync.router)


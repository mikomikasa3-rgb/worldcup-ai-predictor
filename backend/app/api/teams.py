"""球队 REST API。

作用：提供全部球队和按小组筛选功能。
设计原因：路由只处理 HTTP 参数，查询交给 TeamRepository。
交互模块：get_session、TeamRepository 和 TeamResponse。
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.repositories.team_repository import TeamRepository
from app.schemas.team_schema import TeamResponse

router = APIRouter(prefix="/teams", tags=["Teams"])


@router.get("", response_model=list[TeamResponse])
async def get_teams(
    session: Annotated[AsyncSession, Depends(get_session)],
    group: Annotated[str | None, Query(min_length=1, max_length=20)] = None,
) -> list[TeamResponse]:
    """获取全部球队，可通过 group=A 筛选。"""

    teams = await TeamRepository(session).list_all(group)
    return [TeamResponse.model_validate(team) for team in teams]


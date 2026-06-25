"""积分榜 REST API。

作用：返回十二个小组或指定小组的积分榜。
设计原因：Repository 已按小组和排名排序，前端可以直接展示。
交互模块：StandingRepository 和 StandingResponse。
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.repositories.standing_repository import StandingRepository
from app.schemas.standing_schema import StandingResponse

router = APIRouter(prefix="/standings", tags=["Standings"])


@router.get("", response_model=list[StandingResponse])
async def get_standings(
    session: Annotated[AsyncSession, Depends(get_session)],
    group: Annotated[str | None, Query(min_length=1, max_length=20)] = None,
) -> list[StandingResponse]:
    """获取全部积分榜，可通过 group=A 筛选。"""

    rows = await StandingRepository(session).list_all(group)
    return [StandingResponse.model_validate(row) for row in rows]


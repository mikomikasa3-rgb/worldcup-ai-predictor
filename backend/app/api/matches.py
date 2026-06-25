"""比赛 REST API。

作用：提供赛程列表、实时比分和单场详情。
设计原因：列表接口支持过滤和分页，详情接口组合真实数据与预测。
交互模块：MatchRepository、Match Schemas 和数据库 Session。
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.models.enums import MatchStatus
from app.repositories.match_repository import MatchRepository
from app.schemas.match_schema import MatchDetailResponse, MatchResponse

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.get("", response_model=list[MatchResponse])
async def get_matches(
    session: Annotated[AsyncSession, Depends(get_session)],
    match_status: Annotated[MatchStatus | None, Query(alias="status")] = None,
    stage: str | None = None,
    group: str | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 200,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[MatchResponse]:
    """获取全部比赛，可按状态、阶段和小组筛选。"""

    matches = await MatchRepository(session).list_all(
        status=match_status,
        stage=stage,
        group_name=group,
        limit=limit,
        offset=offset,
    )
    return [MatchResponse.model_validate(match) for match in matches]


@router.get("/live", response_model=list[MatchResponse])
async def get_live_matches(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[MatchResponse]:
    """获取当前进行中的比赛。"""

    matches = await MatchRepository(session).list_live()
    return [MatchResponse.model_validate(match) for match in matches]


@router.get("/{match_id}", response_model=MatchDetailResponse)
async def get_match_detail(
    match_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MatchDetailResponse:
    """获取单场比赛、真实比分和已有预测。"""

    match = await MatchRepository(session).get_by_id(match_id)
    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="比赛不存在",
        )
    return MatchDetailResponse.model_validate(match)


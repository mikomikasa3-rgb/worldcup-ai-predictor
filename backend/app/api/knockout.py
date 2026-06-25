"""淘汰赛 REST API。

作用：返回 Round of 32 到 Final 的固定阶段结构。
设计原因：即使未来阶段尚无比赛，前端也能渲染完整树状图骨架。
交互模块：BracketService、MatchRepository 和 Knockout Schema。
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.repositories.match_repository import MatchRepository
from app.schemas.knockout_schema import (
    KnockoutMatchResponse,
    KnockoutStageResponse,
)
from app.schemas.match_schema import MatchResponse
from app.schemas.prediction_schema import PredictionResponse
from app.services.bracket_service import BracketService

router = APIRouter(prefix="/knockout", tags=["Knockout"])


@router.get("", response_model=list[KnockoutStageResponse])
async def get_knockout_bracket(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[KnockoutStageResponse]:
    """获取完整淘汰赛阶段与对阵。"""

    stages = await BracketService(MatchRepository(session)).get_bracket()
    return [
        KnockoutStageResponse(
            stage=stage.stage,
            display_name=stage.display_name,
            matches=[
                KnockoutMatchResponse(
                    match=MatchResponse.model_validate(match),
                    prediction=(
                        PredictionResponse.model_validate(match.prediction)
                        if match.prediction
                        else None
                    ),
                )
                for match in stage.matches
            ],
        )
        for stage in stages
    ]


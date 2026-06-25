"""预测结果 REST API。

作用：读取全部预测和单场比赛预测。
设计原因：第四步只读取持久化结果；预测生成将在第五步实现。
交互模块：PredictionRepository 和 PredictionResponse。
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.repositories.prediction_repository import PredictionRepository
from app.schemas.prediction_schema import PredictionResponse

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.get("", response_model=list[PredictionResponse])
async def get_predictions(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[PredictionResponse]:
    """获取所有当前预测。"""

    predictions = await PredictionRepository(session).list_all()
    return [
        PredictionResponse.model_validate(prediction)
        for prediction in predictions
    ]


@router.get("/{match_id}", response_model=PredictionResponse)
async def get_prediction(
    match_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PredictionResponse:
    """获取指定比赛的预测。"""

    prediction = await PredictionRepository(session).get_by_match_id(match_id)
    if prediction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该比赛还没有预测结果",
        )
    return PredictionResponse.model_validate(prediction)


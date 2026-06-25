"""预测结果数据访问。

作用：查询全部预测或某场比赛的当前预测。
设计原因：集中管理预测读取与 Upsert，避免算法服务直接编写 SQL。
交互模块：Prediction 模型和 predictions 路由。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from typing import Any

from sqlalchemy.orm import selectinload

from app.models.prediction import Prediction


class PredictionRepository:
    """预测查询仓库。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Prediction]:
        """按生成时间倒序返回预测。"""

        statement = (
            select(Prediction)
            .options(selectinload(Prediction.predicted_winner))
            .order_by(Prediction.generated_at.desc())
        )
        return list((await self.session.scalars(statement)).all())

    async def get_by_match_id(self, match_id: int) -> Prediction | None:
        """查询一场比赛的当前预测。"""

        statement = (
            select(Prediction)
            .options(selectinload(Prediction.predicted_winner))
            .where(Prediction.match_id == match_id)
        )
        return await self.session.scalar(statement)


    async def upsert(
        self,
        *,
        match_id: int,
        predicted_home_score: int,
        predicted_away_score: int,
        home_win_probability: float,
        away_win_probability: float,
        draw_probability: float | None,
        predicted_winner_id: int | None,
        reason: str,
        reference_data: dict[str, Any],
        model_version: str,
        data_version: str,
        generated_at: datetime,
    ) -> Prediction:
        """按比赛新增或更新当前预测。"""

        statement = select(Prediction).where(Prediction.match_id == match_id)
        prediction = await self.session.scalar(statement)
        values = {
            "predicted_home_score": predicted_home_score,
            "predicted_away_score": predicted_away_score,
            "home_win_probability": home_win_probability,
            "away_win_probability": away_win_probability,
            "draw_probability": draw_probability,
            "predicted_winner_id": predicted_winner_id,
            "reason": reason,
            "reference_data": reference_data,
            "model_version": model_version,
            "data_version": data_version,
            "generated_at": generated_at,
        }
        if prediction is None:
            prediction = Prediction(match_id=match_id, **values)
            self.session.add(prediction)
            return prediction

        for field_name, value in values.items():
            setattr(prediction, field_name, value)
        return prediction
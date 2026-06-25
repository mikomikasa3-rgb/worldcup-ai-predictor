"""预测 API Schema。

作用：定义预测比分、概率、理由与参考数据响应。
设计原因：第五步算法写入数据库后，前端无需调整即可读取。
交互模块：Prediction 模型、PredictionRepository 和 predictions 路由。
"""

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.schemas.team_schema import TeamSummary


class PredictionResponse(BaseModel):
    """一场比赛的当前系统预测。"""

    id: int
    match_id: int
    predicted_home_score: int
    predicted_away_score: int
    home_win_probability: Decimal
    away_win_probability: Decimal
    draw_probability: Decimal | None
    predicted_winner: TeamSummary | None
    reason: str
    reference_data: dict[str, Any]
    model_version: str
    data_version: str
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


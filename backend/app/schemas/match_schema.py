"""比赛 API Schema。

作用：定义赛程、实时比分和单场详情响应。
设计原因：同一个 Schema 可供列表和详情页复用，保持字段一致。
交互模块：Match 模型、Prediction Schema、matches 路由。
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import MatchStatus
from app.schemas.prediction_schema import PredictionResponse
from app.schemas.team_schema import TeamSummary


class MatchResponse(BaseModel):
    """一场比赛及其真实比分。"""

    id: int
    external_id: str
    stage: str
    group_name: str | None
    home_team: TeamSummary | None
    away_team: TeamSummary | None
    half_time_home_score: int | None
    half_time_away_score: int | None
    home_score: int | None
    away_score: int | None
    status: MatchStatus
    match_time: datetime
    minute: int | None
    winner_team: TeamSummary | None
    data_updated_at: datetime

    model_config = ConfigDict(from_attributes=True)



class MatchDetailResponse(MatchResponse):
    """比赛详情，同时包含系统预测。"""

    prediction: PredictionResponse | None

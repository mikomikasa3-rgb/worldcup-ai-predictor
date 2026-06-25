"""淘汰赛对阵 API Schema。

作用：按阶段返回真实比赛与已有预测。
设计原因：前端树状图需要稳定的阶段分组结构。
交互模块：BracketService、MatchResponse 和 PredictionResponse。
"""

from pydantic import BaseModel

from app.schemas.match_schema import MatchResponse
from app.schemas.prediction_schema import PredictionResponse


class KnockoutMatchResponse(BaseModel):
    """淘汰赛中的一场比赛。"""

    match: MatchResponse
    prediction: PredictionResponse | None


class KnockoutStageResponse(BaseModel):
    """一个淘汰赛阶段。"""

    stage: str
    display_name: str
    matches: list[KnockoutMatchResponse]


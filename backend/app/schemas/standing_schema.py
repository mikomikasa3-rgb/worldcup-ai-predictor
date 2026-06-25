"""积分榜 API Schema。

作用：返回球队排名及胜平负统计。
设计原因：前端可按 group_name 分组并直接渲染表格。
交互模块：Standing 模型、Repository 和 standings 路由。
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.team_schema import TeamSummary


class StandingResponse(BaseModel):
    """一支球队当前的小组积分记录。"""

    id: int
    team: TeamSummary
    group_name: str
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
    rank: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


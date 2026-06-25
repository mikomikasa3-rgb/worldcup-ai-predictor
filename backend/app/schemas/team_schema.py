"""球队 API Schema。

作用：规定球队 JSON 输出字段。
设计原因：API 不直接暴露 SQLAlchemy 内部状态。
交互模块：Team 模型、TeamRepository 和 teams 路由。
"""

from pydantic import BaseModel, ConfigDict


class TeamSummary(BaseModel):
    """嵌入比赛卡片的简要球队资料。"""

    id: int
    name: str
    country_code: str
    flag_url: str | None

    model_config = ConfigDict(from_attributes=True)


class TeamResponse(TeamSummary):
    """球队列表的完整响应。"""

    external_id: str
    group_name: str | None


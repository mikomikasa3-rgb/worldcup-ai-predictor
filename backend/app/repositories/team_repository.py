"""球队数据访问。

作用：集中编写球队查询。
设计原因：API 不应直接拼 SQL，后续过滤规则变化只修改这一层。
交互模块：Team 模型和 teams 路由。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team


class TeamRepository:
    """球队查询仓库。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self, group_name: str | None = None) -> list[Team]:
        """按小组和名称返回球队。"""

        statement = select(Team)
        if group_name:
            statement = statement.where(Team.group_name == group_name.upper())
        statement = statement.order_by(Team.group_name.asc(), Team.name.asc())
        return list((await self.session.scalars(statement)).all())


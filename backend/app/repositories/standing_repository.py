"""积分榜数据访问。

作用：按小组和排名读取积分榜。
设计原因：排序逻辑在数据库层统一完成，前端无需重复排序。
交互模块：Standing 模型和 standings 路由。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.standing import Standing


class StandingRepository:
    """积分榜查询仓库。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(
        self,
        group_name: str | None = None,
    ) -> list[Standing]:
        """按小组、排名返回积分记录。"""

        statement = select(Standing).options(selectinload(Standing.team))
        if group_name:
            statement = statement.where(
                Standing.group_name == group_name.upper()
            )
        statement = statement.order_by(
            Standing.group_name.asc(),
            Standing.rank.asc(),
        )
        return list((await self.session.scalars(statement)).all())


"""比赛数据访问。

作用：查询全部比赛、实时比赛、单场详情与淘汰赛。
设计原因：统一加载球队和预测关系，避免 API 序列化时发生异步懒加载错误。
交互模块：Match 模型、matches 路由和 BracketService。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import MatchStatus
from app.models.match import Match
from app.models.prediction import Prediction


class MatchRepository:
    """比赛查询仓库。"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _base_statement(self):
        """创建预加载球队和预测的公共查询。"""

        return select(Match).options(
            selectinload(Match.home_team),
            selectinload(Match.away_team),
            selectinload(Match.winner_team),
            selectinload(Match.prediction).selectinload(
                Prediction.predicted_winner
            ),
        )

    async def list_all(
        self,
        *,
        status: MatchStatus | None = None,
        stage: str | None = None,
        group_name: str | None = None,
        limit: int = 200,
        offset: int = 0,
    ) -> list[Match]:
        """按可选条件查询比赛。"""

        statement = self._base_statement()
        if status:
            statement = statement.where(Match.status == status)
        if stage:
            statement = statement.where(Match.stage == stage)
        if group_name:
            statement = statement.where(Match.group_name == group_name.upper())
        statement = (
            statement.order_by(Match.match_time.asc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.scalars(statement)).unique().all())

    async def list_live(self) -> list[Match]:
        """返回当前进行中的比赛。"""

        return await self.list_all(status=MatchStatus.LIVE)

    async def get_by_id(self, match_id: int) -> Match | None:
        """按内部主键查询单场比赛。"""

        statement = self._base_statement().where(Match.id == match_id)
        return await self.session.scalar(statement)

    async def list_knockout(self) -> list[Match]:
        """返回全部淘汰赛阶段比赛。"""

        stages = (
            "round_of_32",
            "round_of_16",
            "quarter_final",
            "semi_final",
            "final",
        )
        statement = (
            self._base_statement()
            .where(Match.stage.in_(stages))
            .order_by(Match.match_time.asc())
        )
        return list((await self.session.scalars(statement)).unique().all())


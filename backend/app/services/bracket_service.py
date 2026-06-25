"""淘汰赛对阵服务。

作用：把数据库中的淘汰赛按固定阶段顺序分组。
设计原因：树状图需要完整阶段，即使某阶段尚无比赛也应返回空数组。
交互模块：MatchRepository、knockout 路由和前端 KnockoutBracket。
"""

from dataclasses import dataclass

from app.models.match import Match
from app.repositories.match_repository import MatchRepository

STAGE_LABELS = (
    ("round_of_32", "Round of 32"),
    ("round_of_16", "Round of 16"),
    ("quarter_final", "Quarter Final"),
    ("semi_final", "Semi Final"),
    ("final", "Final"),
)


@dataclass(frozen=True, slots=True)
class BracketStage:
    """一个淘汰赛阶段及其比赛。"""

    stage: str
    display_name: str
    matches: list[Match]


class BracketService:
    """生成前端可直接渲染的淘汰赛分组。"""

    def __init__(self, repository: MatchRepository) -> None:
        self.repository = repository

    async def get_bracket(self) -> list[BracketStage]:
        """按世界杯淘汰赛顺序返回阶段。"""

        matches = await self.repository.list_knockout()
        grouped: dict[str, list[Match]] = {
            stage: [] for stage, _ in STAGE_LABELS
        }
        for match in matches:
            if match.stage in grouped:
                grouped[match.stage].append(match)

        return [
            BracketStage(
                stage=stage,
                display_name=label,
                matches=grouped[stage],
            )
            for stage, label in STAGE_LABELS
        ]


"""小组积分榜数据模型。

作用：
    保存每支球队当前的小组赛统计和排名。

设计原因：
    虽然积分榜可以由比赛结果重新计算，但保存同步后的快照能快速响应前端，
    也便于比较外部 API 数据和本地计算结果。

交互模块：
    Team 模型，以及后续 StandingRepository、StandingsService 和预测器。
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.team import Team


class Standing(Base):
    """一支球队在小组中的积分榜记录。"""

    __tablename__ = "standings"
    __table_args__ = (
        UniqueConstraint("team_id", name="uq_standings_team_id"),
        CheckConstraint("played >= 0", name="ck_standings_played_non_negative"),
        CheckConstraint("wins >= 0", name="ck_standings_wins_non_negative"),
        CheckConstraint("draws >= 0", name="ck_standings_draws_non_negative"),
        CheckConstraint("losses >= 0", name="ck_standings_losses_non_negative"),
        CheckConstraint("goals_for >= 0", name="ck_standings_goals_for_non_negative"),
        CheckConstraint(
            "goals_against >= 0",
            name="ck_standings_goals_against_non_negative",
        ),
        CheckConstraint("points >= 0", name="ck_standings_points_non_negative"),
        CheckConstraint("rank > 0", name="ck_standings_rank_positive"),
        Index("ix_standings_group_rank", "group_name", "rank"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(
        ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False,
    )
    group_name: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    played: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    draws: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    losses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    goals_for: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    goals_against: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    goal_difference: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    team: Mapped["Team"] = relationship(back_populates="standing")


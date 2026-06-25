"""比赛数据模型。

作用：
    保存赛程、实时状态、半场比分、全场比分和真实胜者。

设计原因：
    外部 API 数据先落库，前端和预测算法再读取该表，从而避免系统直接依赖
    第三方 API 的临时响应。

交互模块：
    Team、Prediction 模型，以及后续 MatchRepository 和 data_sync。
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import MatchStatus

if TYPE_CHECKING:
    from app.models.prediction import Prediction
    from app.models.team import Team


class Match(Base):
    """一场世界杯比赛。"""

    __tablename__ = "matches"
    __table_args__ = (
        UniqueConstraint(
            "source_api",
            "external_id",
            name="uq_matches_source_external_id",
        ),
        CheckConstraint(
            "home_score IS NULL OR home_score >= 0",
            name="ck_matches_home_score_non_negative",
        ),
        CheckConstraint(
            "away_score IS NULL OR away_score >= 0",
            name="ck_matches_away_score_non_negative",
        ),
        CheckConstraint(
            "minute IS NULL OR minute >= 0",
            name="ck_matches_minute_non_negative",
        ),
        Index("ix_matches_status_match_time", "status", "match_time"),
        Index("ix_matches_stage_match_time", "stage", "match_time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source_api: Mapped[str] = mapped_column(String(50), nullable=False)
    external_id: Mapped[str] = mapped_column(String(100), nullable=False)
    stage: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    group_name: Mapped[str | None] = mapped_column(String(20), index=True)

    home_team_id: Mapped[int | None] = mapped_column(
        ForeignKey("teams.id", ondelete="RESTRICT"),
        index=True,
    )
    away_team_id: Mapped[int | None] = mapped_column(
        ForeignKey("teams.id", ondelete="RESTRICT"),
        index=True,
    )

    # 淘汰赛对阵可能尚未确定，因此球队和比分允许暂时为空。
    half_time_home_score: Mapped[int | None] = mapped_column(Integer)
    half_time_away_score: Mapped[int | None] = mapped_column(Integer)
    home_score: Mapped[int | None] = mapped_column(Integer)
    away_score: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[MatchStatus] = mapped_column(
        Enum(
            MatchStatus,
            name="match_status",
            native_enum=False,
            values_callable=lambda enum_class: [item.value for item in enum_class],
        ),
        default=MatchStatus.SCHEDULED,
        nullable=False,
        index=True,
    )
    match_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )
    minute: Mapped[int | None] = mapped_column(Integer)
    winner_team_id: Mapped[int | None] = mapped_column(
        ForeignKey("teams.id", ondelete="SET NULL"),
        index=True,
    )
    data_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    home_team: Mapped["Team | None"] = relationship(
        back_populates="home_matches",
        foreign_keys=[home_team_id],
    )
    away_team: Mapped["Team | None"] = relationship(
        back_populates="away_matches",
        foreign_keys=[away_team_id],
    )
    winner_team: Mapped["Team | None"] = relationship(
        back_populates="won_matches",
        foreign_keys=[winner_team_id],
    )
    prediction: Mapped["Prediction | None"] = relationship(
        back_populates="match",
        cascade="all, delete-orphan",
        uselist=False,
    )


"""球队数据模型。

作用：
    保存世界杯球队的基础资料和外部 API 标识。

设计原因：
    比赛、积分榜和预测都需要引用球队。球队资料单独存表可以避免重复保存
    名称、国旗和国家代码。

交互模块：
    Match、Standing、Prediction 模型，以及后续 TeamRepository。
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.match import Match
    from app.models.prediction import Prediction
    from app.models.standing import Standing


class Team(Base):
    """世界杯参赛球队。"""

    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint(
            "source_api",
            "external_id",
            name="uq_teams_source_external_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source_api: Mapped[str] = mapped_column(String(50), nullable=False)
    external_id: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    country_code: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    flag_url: Mapped[str | None] = mapped_column(String(500))
    group_name: Mapped[str | None] = mapped_column(String(20), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    home_matches: Mapped[list["Match"]] = relationship(
        back_populates="home_team",
        foreign_keys="Match.home_team_id",
    )
    away_matches: Mapped[list["Match"]] = relationship(
        back_populates="away_team",
        foreign_keys="Match.away_team_id",
    )
    won_matches: Mapped[list["Match"]] = relationship(
        back_populates="winner_team",
        foreign_keys="Match.winner_team_id",
    )
    standing: Mapped["Standing | None"] = relationship(back_populates="team")
    predicted_wins: Mapped[list["Prediction"]] = relationship(
        back_populates="predicted_winner",
        foreign_keys="Prediction.predicted_winner_id",
    )


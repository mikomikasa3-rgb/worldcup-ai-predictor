"""系统预测结果模型。

作用：
    保存预测比分、胜平负概率、预测晋级球队、解释文本和数据依据。

设计原因：
    预测结果需要稳定展示并可追溯，因此不能只在请求时临时计算。data_version
    和 reference_data 可以说明一次预测使用了哪个版本的数据。

交互模块：
    Match、Team 模型，以及后续 PredictionRepository 和 predictor 模块。
"""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.match import Match
    from app.models.team import Team


class Prediction(Base):
    """系统对一场比赛生成的当前预测。"""

    __tablename__ = "predictions"
    __table_args__ = (
        UniqueConstraint("match_id", name="uq_predictions_match_id"),
        CheckConstraint(
            "predicted_home_score >= 0",
            name="ck_predictions_home_score_non_negative",
        ),
        CheckConstraint(
            "predicted_away_score >= 0",
            name="ck_predictions_away_score_non_negative",
        ),
        CheckConstraint(
            "home_win_probability BETWEEN 0 AND 1",
            name="ck_predictions_home_probability_range",
        ),
        CheckConstraint(
            "away_win_probability BETWEEN 0 AND 1",
            name="ck_predictions_away_probability_range",
        ),
        CheckConstraint(
            "draw_probability IS NULL OR draw_probability BETWEEN 0 AND 1",
            name="ck_predictions_draw_probability_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(
        ForeignKey("matches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    predicted_home_score: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_away_score: Mapped[int] = mapped_column(Integer, nullable=False)
    home_win_probability: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        nullable=False,
    )
    away_win_probability: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        nullable=False,
    )
    draw_probability: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    predicted_winner_id: Mapped[int | None] = mapped_column(
        ForeignKey("teams.id", ondelete="SET NULL"),
        index=True,
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    reference_data: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )
    model_version: Mapped[str] = mapped_column(
        String(50),
        default="simple-v1",
        nullable=False,
    )
    data_version: Mapped[str] = mapped_column(String(100), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    match: Mapped["Match"] = relationship(back_populates="prediction")
    predicted_winner: Mapped["Team | None"] = relationship(
        back_populates="predicted_wins",
        foreign_keys=[predicted_winner_id],
    )


"""预测生成业务服务。

作用：读取数据库真实比赛，调用预测器，并新增或更新 predictions 表。
设计原因：算法保持纯计算，数据库事务和数据版本管理由 Service 负责。
交互模块：PredictionRepository、SimpleScorePredictor、Models 和同步 API。
"""

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import MatchStatus
from app.models.match import Match
from app.models.team import Team
from app.predictor.simple_score_predictor import SimpleScorePredictor
from app.predictor.statistics import build_team_statistics
from app.repositories.prediction_repository import PredictionRepository


@dataclass(frozen=True, slots=True)
class PredictionUpdateResult:
    """一次批量预测更新的摘要。"""

    records_processed: int
    model_version: str
    data_version: str
    message: str


class PredictionService:
    """根据数据库内已完成比赛更新未来比赛预测。"""

    def __init__(
        self,
        session: AsyncSession,
        predictor: SimpleScorePredictor | None = None,
    ) -> None:
        self.session = session
        self.predictor = predictor or SimpleScorePredictor()
        self.repository = PredictionRepository(session)

    async def update_predictions(self) -> PredictionUpdateResult:
        """为主客队已确定的未来比赛生成当前预测。"""

        teams = list((await self.session.scalars(select(Team))).all())
        team_map = {team.id: team for team in teams}

        completed_statement = (
            select(Match)
            .where(Match.status == MatchStatus.FINISHED)
            .order_by(Match.match_time.asc())
        )
        completed_matches = list(
            (await self.session.scalars(completed_statement)).all()
        )

        future_statement = (
            select(Match)
            .where(
                Match.status.in_(
                    [MatchStatus.SCHEDULED, MatchStatus.POSTPONED]
                ),
                Match.home_team_id.is_not(None),
                Match.away_team_id.is_not(None),
            )
            .order_by(Match.match_time.asc())
        )
        future_matches = list(
            (await self.session.scalars(future_statement)).all()
        )

        statistics = build_team_statistics(teams, completed_matches)
        tournament_average_goals = self._tournament_average_goals(
            completed_matches
        )
        data_version = self._data_version(completed_matches)
        generated_at = datetime.now(UTC)
        count = 0

        for match in future_matches:
            home_team = team_map.get(match.home_team_id)
            away_team = team_map.get(match.away_team_id)
            if home_team is None or away_team is None:
                continue

            output = self.predictor.predict(
                match=match,
                home_team=home_team,
                away_team=away_team,
                home_stats=statistics[home_team.id],
                away_stats=statistics[away_team.id],
                tournament_average_goals=tournament_average_goals,
            )
            await self.repository.upsert(
                match_id=match.id,
                predicted_home_score=output.predicted_home_score,
                predicted_away_score=output.predicted_away_score,
                home_win_probability=output.home_win_probability,
                away_win_probability=output.away_win_probability,
                draw_probability=output.draw_probability,
                predicted_winner_id=output.predicted_winner_id,
                reason=output.reason,
                reference_data=output.reference_data,
                model_version=output.model_version,
                data_version=data_version,
                generated_at=generated_at,
            )
            count += 1

        await self.session.commit()
        return PredictionUpdateResult(
            records_processed=count,
            model_version=self.predictor.model_version,
            data_version=data_version,
            message=f"已更新 {count} 场未来比赛预测",
        )

    def _tournament_average_goals(
        self,
        completed_matches: list[Match],
    ) -> float:
        """计算每场总进球；无历史数据时使用默认值 2.7。"""

        valid = [
            match
            for match in completed_matches
            if match.home_score is not None and match.away_score is not None
        ]
        if not valid:
            return 2.7
        return sum(
            match.home_score + match.away_score
            for match in valid
            if match.home_score is not None and match.away_score is not None
        ) / len(valid)

    def _data_version(self, completed_matches: list[Match]) -> str:
        """使用最近真实比赛更新时间标识预测数据版本。"""

        timestamps = [
            (
                match.data_updated_at.astimezone(UTC)
                if match.data_updated_at.tzinfo is not None
                else match.data_updated_at.replace(tzinfo=UTC)
            )
            for match in completed_matches
            if match.data_updated_at is not None
        ]
        if not timestamps:
            return "no-completed-matches"
        return max(timestamps).isoformat()


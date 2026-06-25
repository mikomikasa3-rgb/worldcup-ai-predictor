"""简单比分预测器测试。

作用：验证小组赛和淘汰赛输出字段与可解释依据。
设计原因：防止算法升级时破坏概率、晋级球队或 JSON 数据结构。
交互模块：SimpleScorePredictor 和 TeamStatistics。
"""

from datetime import UTC, datetime

import pytest

from app.models.enums import MatchStatus
from app.models.match import Match
from app.models.team import Team
from app.predictor.simple_score_predictor import SimpleScorePredictor
from app.predictor.types import TeamStatistics


def _team(team_id: int, name: str) -> Team:
    return Team(
        id=team_id,
        source_api="test",
        external_id=str(team_id),
        name=name,
        country_code=name[:3].upper(),
    )


def _match(stage: str) -> Match:
    return Match(
        id=20,
        source_api="test",
        external_id="20",
        stage=stage,
        home_team_id=1,
        away_team_id=2,
        status=MatchStatus.SCHEDULED,
        match_time=datetime(2026, 7, 2, tzinfo=UTC),
    )


def test_group_prediction_has_draw_probability() -> None:
    output = SimpleScorePredictor().predict(
        match=_match("group"),
        home_team=_team(1, "Alpha"),
        away_team=_team(2, "Beta"),
        home_stats=TeamStatistics(
            team_id=1,
            team_name="Alpha",
            played=3,
            wins=2,
            draws=1,
            goals_for=6,
            goals_against=2,
            points=7,
        ),
        away_stats=TeamStatistics(
            team_id=2,
            team_name="Beta",
            played=3,
            wins=1,
            draws=1,
            losses=1,
            goals_for=3,
            goals_against=3,
            points=4,
        ),
        tournament_average_goals=2.6,
    )

    assert output.draw_probability is not None
    assert (
        output.home_win_probability
        + output.draw_probability
        + output.away_win_probability
    ) == pytest.approx(1.0)
    assert output.home_win_probability > output.away_win_probability
    assert "home" in output.reference_data
    assert output.reason.endswith("。")


def test_knockout_prediction_has_winner_and_no_draw() -> None:
    output = SimpleScorePredictor().predict(
        match=_match("round_of_16"),
        home_team=_team(1, "Alpha"),
        away_team=_team(2, "Beta"),
        home_stats=TeamStatistics(
            team_id=1,
            team_name="Alpha",
            played=4,
            wins=3,
            draws=1,
            goals_for=8,
            goals_against=2,
            points=10,
            knockout_wins=1,
        ),
        away_stats=TeamStatistics(
            team_id=2,
            team_name="Beta",
            played=4,
            wins=1,
            draws=2,
            losses=1,
            goals_for=4,
            goals_against=4,
            points=5,
        ),
        tournament_average_goals=2.5,
    )

    assert output.draw_probability is None
    assert output.predicted_winner_id == 1
    assert output.predicted_home_score != output.predicted_away_score
    assert (
        output.home_win_probability + output.away_win_probability
    ) == pytest.approx(1.0)


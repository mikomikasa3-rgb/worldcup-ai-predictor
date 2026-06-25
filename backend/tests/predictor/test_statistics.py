"""球队统计测试。

作用：验证胜平负、进失球、淘汰赛晋级和路径强度。
设计原因：算法输出是否可信首先取决于输入统计是否正确。
交互模块：statistics、Team 和 Match。
"""

from datetime import UTC, datetime

from app.models.enums import MatchStatus
from app.models.match import Match
from app.models.team import Team
from app.predictor.statistics import build_team_statistics


def test_build_statistics_counts_penalty_winner() -> None:
    home = Team(
        id=1,
        source_api="test",
        external_id="1",
        name="Alpha",
        country_code="ALP",
    )
    away = Team(
        id=2,
        source_api="test",
        external_id="2",
        name="Beta",
        country_code="BET",
    )
    match = Match(
        id=10,
        source_api="test",
        external_id="10",
        stage="round_of_32",
        home_team_id=1,
        away_team_id=2,
        home_score=1,
        away_score=1,
        winner_team_id=1,
        status=MatchStatus.FINISHED,
        match_time=datetime(2026, 7, 1, tzinfo=UTC),
    )

    stats = build_team_statistics([home, away], [match])

    assert stats[1].wins == 1
    assert stats[1].knockout_wins == 1
    assert stats[2].losses == 1


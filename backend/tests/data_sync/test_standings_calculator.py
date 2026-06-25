"""验证本地积分榜计算与排序。"""

from datetime import UTC, datetime

from app.data_sync.standings_calculator import calculate_group_standings
from app.models.enums import MatchStatus
from app.models.match import Match
from app.models.team import Team


def test_calculate_group_standings() -> None:
    team_a = Team(
        id=1,
        source_api="test",
        external_id="a",
        name="Alpha",
        country_code="ALP",
    )
    team_b = Team(
        id=2,
        source_api="test",
        external_id="b",
        name="Beta",
        country_code="BET",
    )
    match = Match(
        source_api="test",
        external_id="m1",
        stage="group",
        group_name="A",
        home_team_id=1,
        away_team_id=2,
        home_score=2,
        away_score=1,
        status=MatchStatus.FINISHED,
        match_time=datetime(2026, 6, 11, tzinfo=UTC),
    )

    rows = calculate_group_standings(
        matches=[match],
        teams={1: team_a, 2: team_b},
    )

    assert rows[0].team_id == 1
    assert rows[0].points == 3
    assert rows[0].rank == 1
    assert rows[1].team_id == 2
    assert rows[1].points == 0


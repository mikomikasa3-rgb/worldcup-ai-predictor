"""验证第三方 JSON 能转换为项目统一格式。"""

from app.data_sync.mappers.football_data import (
    map_matches,
    map_standings,
    map_teams,
)
from app.models.enums import MatchStatus


def test_map_teams() -> None:
    payload = {
        "teams": [
            {
                "id": 1,
                "name": "Example FC",
                "tla": "EXA",
                "crest": "https://example.com/flag.svg",
            }
        ]
    }

    teams = map_teams(payload)

    assert len(teams) == 1
    assert teams[0].external_id == "1"
    assert teams[0].country_code == "EXA"


def test_map_live_match() -> None:
    payload = {
        "matches": [
            {
                "id": 99,
                "utcDate": "2026-06-11T19:00:00Z",
                "status": "IN_PLAY",
                "stage": "GROUP_STAGE",
                "group": "GROUP_A",
                "homeTeam": {"id": 1},
                "awayTeam": {"id": 2},
                "score": {
                    "winner": "HOME_TEAM",
                    "halfTime": {"home": 1, "away": 0},
                    "fullTime": {"home": 2, "away": 1},
                },
            }
        ]
    }

    matches = map_matches(payload)

    assert matches[0].status == MatchStatus.LIVE
    assert matches[0].stage == "group"
    assert matches[0].group_name == "A"
    assert matches[0].winner_external_id == "1"


def test_map_total_standings_only() -> None:
    payload = {
        "standings": [
            {
                "type": "TOTAL",
                "group": "GROUP_A",
                "table": [
                    {
                        "position": 1,
                        "team": {"id": 1},
                        "playedGames": 3,
                        "won": 2,
                        "draw": 1,
                        "lost": 0,
                        "points": 7,
                        "goalsFor": 5,
                        "goalsAgainst": 2,
                        "goalDifference": 3,
                    }
                ],
            },
            {"type": "HOME", "group": "GROUP_A", "table": []},
        ]
    }

    standings = map_standings(payload)

    assert len(standings) == 1
    assert standings[0].group_name == "A"
    assert standings[0].points == 7


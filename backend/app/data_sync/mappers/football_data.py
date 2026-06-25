"""football-data.org JSON 映射器。

作用：
    将供应商字段转换为项目内部 TeamData、MatchData 和 StandingData。

设计原因：
    外部状态如 IN_PLAY、GROUP_STAGE 不应该直接进入业务层。集中映射可以保持
    数据库值一致，也便于用固定 JSON 编写单元测试。

交互模块：
    football-data.org 客户端、DTO 和 DataSyncService。
"""

from datetime import datetime
from typing import Any

from app.data_sync.dtos import MatchData, StandingData, TeamData
from app.models.enums import MatchStatus

STATUS_MAP = {
    "SCHEDULED": MatchStatus.SCHEDULED,
    "TIMED": MatchStatus.SCHEDULED,
    "IN_PLAY": MatchStatus.LIVE,
    "PAUSED": MatchStatus.LIVE,
    "FINISHED": MatchStatus.FINISHED,
    "POSTPONED": MatchStatus.POSTPONED,
    "SUSPENDED": MatchStatus.POSTPONED,
    "CANCELLED": MatchStatus.CANCELLED,
}

STAGE_MAP = {
    "GROUP_STAGE": "group",
    "LAST_32": "round_of_32",
    "LAST_16": "round_of_16",
    "QUARTER_FINALS": "quarter_final",
    "SEMI_FINALS": "semi_final",
    "THIRD_PLACE": "third_place",
    "FINAL": "final",
}


def map_teams(payload: dict[str, Any]) -> list[TeamData]:
    """把球队响应转换为内部球队列表。"""

    result: list[TeamData] = []
    for item in payload.get("teams", []):
        external_id = item.get("id")
        name = item.get("name")
        if external_id is None or not name:
            continue

        area = item.get("area") or {}
        country_code = item.get("tla") or area.get("code") or "TBD"
        result.append(
            TeamData(
                external_id=str(external_id),
                name=str(name),
                country_code=str(country_code)[:3].upper(),
                flag_url=item.get("crest"),
            )
        )
    return result


def map_matches(payload: dict[str, Any]) -> list[MatchData]:
    """把比赛响应转换为内部比赛列表。"""

    result: list[MatchData] = []
    for item in payload.get("matches", []):
        external_id = item.get("id")
        utc_date = item.get("utcDate")
        if external_id is None or not utc_date:
            continue

        home_team = item.get("homeTeam") or {}
        away_team = item.get("awayTeam") or {}
        score = item.get("score") or {}
        half_time = score.get("halfTime") or {}
        full_time = score.get("fullTime") or {}
        winner = score.get("winner")

        result.append(
            MatchData(
                external_id=str(external_id),
                stage=STAGE_MAP.get(
                    str(item.get("stage", "")).upper(),
                    str(item.get("stage", "unknown")).lower(),
                ),
                group_name=_normalise_group(item.get("group")),
                home_team_external_id=_optional_id(home_team.get("id")),
                away_team_external_id=_optional_id(away_team.get("id")),
                half_time_home_score=half_time.get("home"),
                half_time_away_score=half_time.get("away"),
                home_score=full_time.get("home"),
                away_score=full_time.get("away"),
                status=STATUS_MAP.get(
                    str(item.get("status", "")).upper(),
                    MatchStatus.SCHEDULED,
                ),
                match_time=_parse_datetime(str(utc_date)),
                # football-data.org 的比赛资源通常不提供实时分钟，保留空值。
                minute=item.get("minute"),
                winner_external_id=_winner_external_id(
                    winner,
                    home_team,
                    away_team,
                ),
            )
        )
    return result


def map_standings(payload: dict[str, Any]) -> list[StandingData]:
    """提取 TOTAL 类型的小组积分榜。"""

    result: list[StandingData] = []
    for standing in payload.get("standings", []):
        if standing.get("type") not in {None, "TOTAL"}:
            continue

        group_name = _normalise_group(standing.get("group"))
        if not group_name:
            continue

        for row in standing.get("table", []):
            team = row.get("team") or {}
            external_id = team.get("id")
            if external_id is None:
                continue

            result.append(
                StandingData(
                    team_external_id=str(external_id),
                    group_name=group_name,
                    played=int(row.get("playedGames", 0)),
                    wins=int(row.get("won", 0)),
                    draws=int(row.get("draw", 0)),
                    losses=int(row.get("lost", 0)),
                    goals_for=int(row.get("goalsFor", 0)),
                    goals_against=int(row.get("goalsAgainst", 0)),
                    goal_difference=int(row.get("goalDifference", 0)),
                    points=int(row.get("points", 0)),
                    rank=int(row.get("position", 0)),
                )
            )
    return result


def _parse_datetime(value: str) -> datetime:
    """将 API 的 UTC 时间转换为带时区 datetime。"""

    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _normalise_group(value: Any) -> str | None:
    """把 GROUP_A、Group A 等格式统一为 A。"""

    if not value:
        return None
    group = str(value).strip().upper().replace("GROUP_", "").replace("GROUP ", "")
    return group or None


def _optional_id(value: Any) -> str | None:
    """将可空外部 ID 转为字符串。"""

    return None if value is None else str(value)


def _winner_external_id(
    winner: Any,
    home_team: dict[str, Any],
    away_team: dict[str, Any],
) -> str | None:
    """根据 HOME_TEAM 或 AWAY_TEAM 找到真实胜者 ID。"""

    if winner == "HOME_TEAM":
        return _optional_id(home_team.get("id"))
    if winner == "AWAY_TEAM":
        return _optional_id(away_team.get("id"))
    return None


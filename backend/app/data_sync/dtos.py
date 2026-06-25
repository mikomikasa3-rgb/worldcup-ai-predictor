"""同步模块内部使用的数据对象。

作用：
    定义与具体供应商无关的球队、比赛和积分榜数据格式。

设计原因：
    Mapper 负责把第三方 JSON 转换为这些对象，Service 只处理统一格式。
    将来接入 API-Football 时，无需重写数据库同步逻辑。

交互模块：
    mappers、DataSyncService 和 standings_calculator。
"""

from dataclasses import dataclass
from datetime import datetime

from app.models.enums import MatchStatus


@dataclass(frozen=True, slots=True)
class TeamData:
    """一支球队的供应商无关数据。"""

    external_id: str
    name: str
    country_code: str
    flag_url: str | None
    group_name: str | None = None


@dataclass(frozen=True, slots=True)
class MatchData:
    """一场比赛的供应商无关数据。"""

    external_id: str
    stage: str
    group_name: str | None
    home_team_external_id: str | None
    away_team_external_id: str | None
    half_time_home_score: int | None
    half_time_away_score: int | None
    home_score: int | None
    away_score: int | None
    status: MatchStatus
    match_time: datetime
    minute: int | None
    winner_external_id: str | None


@dataclass(frozen=True, slots=True)
class StandingData:
    """一支球队的当前小组积分数据。"""

    team_external_id: str
    group_name: str
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
    rank: int


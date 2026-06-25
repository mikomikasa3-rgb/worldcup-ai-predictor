"""本地小组积分榜计算器。

作用：
    当供应商不提供杯赛 standings 时，根据数据库中已结束的小组赛计算积分榜。

设计原因：
    football-data.org 文档说明 CUP 类型赛事的 standings 可能不可用。MVP 仍需
    可运行，因此提供一个简单回退方案。

交互模块：
    Match、Team 模型和 DataSyncService。
"""

from collections import defaultdict
from dataclasses import dataclass

from app.models.match import Match
from app.models.team import Team


@dataclass(slots=True)
class CalculatedStanding:
    """本地计算过程中的可变积分记录。"""

    team_id: int
    group_name: str
    team_name: str
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    points: int = 0
    rank: int = 0

    @property
    def goal_difference(self) -> int:
        """计算净胜球。"""

        return self.goals_for - self.goals_against


def calculate_group_standings(
    matches: list[Match],
    teams: dict[int, Team],
) -> list[CalculatedStanding]:
    """根据已结束小组赛计算积分，并按基础规则排序。

    第一版排序依据为积分、净胜球、进球数和球队名称。FIFA 完整同分规则还包含
    相互战绩和公平竞赛分，将在后续需要时扩展。
    """

    rows: dict[int, CalculatedStanding] = {}
    groups: dict[str, list[CalculatedStanding]] = defaultdict(list)

    for match in matches:
        if (
            not match.group_name
            or match.home_team_id is None
            or match.away_team_id is None
            or match.home_team_id not in teams
            or match.away_team_id not in teams
            or match.home_score is None
            or match.away_score is None
        ):
            continue

        home = _get_or_create_row(rows, teams[match.home_team_id], match.group_name)
        away = _get_or_create_row(rows, teams[match.away_team_id], match.group_name)

        home.played += 1
        away.played += 1
        home.goals_for += match.home_score
        home.goals_against += match.away_score
        away.goals_for += match.away_score
        away.goals_against += match.home_score

        if match.home_score > match.away_score:
            home.wins += 1
            away.losses += 1
            home.points += 3
        elif match.home_score < match.away_score:
            away.wins += 1
            home.losses += 1
            away.points += 3
        else:
            home.draws += 1
            away.draws += 1
            home.points += 1
            away.points += 1

    for row in rows.values():
        groups[row.group_name].append(row)

    result: list[CalculatedStanding] = []
    for group_rows in groups.values():
        group_rows.sort(
            key=lambda row: (
                -row.points,
                -row.goal_difference,
                -row.goals_for,
                row.team_name,
            )
        )
        for rank, row in enumerate(group_rows, start=1):
            row.rank = rank
            result.append(row)
    return result


def _get_or_create_row(
    rows: dict[int, CalculatedStanding],
    team: Team,
    group_name: str,
) -> CalculatedStanding:
    """取得球队积分记录，不存在时创建。"""

    if team.id not in rows:
        rows[team.id] = CalculatedStanding(
            team_id=team.id,
            group_name=group_name,
            team_name=team.name,
        )
    return rows[team.id]


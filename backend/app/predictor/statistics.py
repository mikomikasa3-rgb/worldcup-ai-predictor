"""球队统计生成器。

作用：把已完成比赛转换为每支球队的累计指标和晋级路径强度。
设计原因：预测算法只接收整理后的统计，不直接遍历 ORM 查询结果。
交互模块：Match、Team、TeamStatistics 和 PredictionService。
"""

from app.models.match import Match
from app.models.team import Team
from app.predictor.types import TeamStatistics

KNOCKOUT_STAGES = {
    "round_of_32",
    "round_of_16",
    "quarter_final",
    "semi_final",
    "final",
}


def build_team_statistics(
    teams: list[Team],
    completed_matches: list[Match],
) -> dict[int, TeamStatistics]:
    """根据本届世界杯已完成比赛生成球队统计。"""

    stats = {
        team.id: TeamStatistics(team_id=team.id, team_name=team.name)
        for team in teams
    }

    for match in completed_matches:
        if (
            match.home_team_id not in stats
            or match.away_team_id not in stats
            or match.home_score is None
            or match.away_score is None
        ):
            continue

        home = stats[match.home_team_id]
        away = stats[match.away_team_id]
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
            if match.stage in KNOCKOUT_STAGES:
                home.knockout_wins += 1
        elif match.home_score < match.away_score:
            away.wins += 1
            home.losses += 1
            away.points += 3
            if match.stage in KNOCKOUT_STAGES:
                away.knockout_wins += 1
        elif (
            match.stage in KNOCKOUT_STAGES
            and match.winner_team_id in {match.home_team_id, match.away_team_id}
        ):
            # 点球大战可能在全场比分相同后产生真实晋级球队。
            winner = home if match.winner_team_id == match.home_team_id else away
            loser = away if winner is home else home
            winner.wins += 1
            winner.points += 3
            winner.knockout_wins += 1
            loser.losses += 1
        else:
            home.draws += 1
            away.draws += 1
            home.points += 1
            away.points += 1

    # 第二遍使用对手积分效率估算晋级路径强度。
    for match in completed_matches:
        if (
            match.home_team_id not in stats
            or match.away_team_id not in stats
        ):
            continue
        home = stats[match.home_team_id]
        away = stats[match.away_team_id]
        home.opponent_strength_sum += _normalised_strength(away)
        away.opponent_strength_sum += _normalised_strength(home)

    return stats


def _normalised_strength(stats: TeamStatistics) -> float:
    """将对手积分效率压缩到 0 到 1。"""

    return min(max(stats.points_per_game / 3.0, 0.0), 1.0)


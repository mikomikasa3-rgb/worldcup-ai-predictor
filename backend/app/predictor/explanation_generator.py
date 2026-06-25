"""中文预测理由生成器。

作用：把算法指标转换为用户能理解的预测说明。
设计原因：作品集重点是可解释预测，不能只显示一个神秘比分。
交互模块：simple_score_predictor 和比赛详情页。
"""

from app.predictor.types import TeamStatistics


def generate_explanation(
    home: TeamStatistics,
    away: TeamStatistics,
    home_rating: float,
    away_rating: float,
    is_knockout: bool,
) -> str:
    """根据最重要的差异生成简洁中文理由。"""

    reasons: list[str] = []

    if home.goal_difference_per_game > away.goal_difference_per_game + 0.3:
        reasons.append(
            f"{home.team_name}场均净胜球更高，攻防表现更稳定"
        )
    elif away.goal_difference_per_game > home.goal_difference_per_game + 0.3:
        reasons.append(
            f"{away.team_name}场均净胜球更高，整体攻防占优"
        )

    if home.win_rate > away.win_rate + 0.15:
        reasons.append(f"{home.team_name}在已完成比赛中的胜率更高")
    elif away.win_rate > home.win_rate + 0.15:
        reasons.append(f"{away.team_name}在已完成比赛中的胜率更高")

    if is_knockout:
        if home.knockout_wins > away.knockout_wins:
            reasons.append(f"{home.team_name}已有更多淘汰赛晋级表现")
        elif away.knockout_wins > home.knockout_wins:
            reasons.append(f"{away.team_name}已有更多淘汰赛晋级表现")

    if abs(home.path_strength - away.path_strength) >= 0.12:
        stronger = home if home.path_strength > away.path_strength else away
        reasons.append(f"{stronger.team_name}此前面对的对手整体更强")

    if not reasons:
        reasons.append("双方当前攻防数据接近，比赛预计较为均衡")

    rating_gap = abs(home_rating - away_rating)
    if rating_gap < 3:
        reasons.append("综合评分差距较小，预测存在较高不确定性")

    return "；".join(reasons[:3]) + "。"


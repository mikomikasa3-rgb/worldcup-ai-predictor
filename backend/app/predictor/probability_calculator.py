"""胜平负概率计算。

作用：根据双方评分差计算小组赛胜平负或淘汰赛晋级概率。
设计原因：使用简单 Logistic 曲线，结果稳定、可解释且概率总和严格为 1。
交互模块：simple_score_predictor。
"""

from math import exp


def calculate_group_probabilities(
    rating_difference: float,
) -> tuple[float, float, float]:
    """返回主胜、平局、客胜概率。"""

    home_share = _logistic(rating_difference / 12.0)
    draw = _clamp(0.28 - abs(rating_difference) * 0.004, 0.16, 0.28)
    decisive = 1.0 - draw
    home = decisive * home_share
    away = decisive * (1.0 - home_share)
    return _normalise_three(home, draw, away)


def calculate_knockout_probabilities(
    rating_difference: float,
) -> tuple[float, float]:
    """返回主队和客队晋级概率。"""

    home = _logistic(rating_difference / 12.0)
    home = _clamp(home, 0.08, 0.92)
    away = 1.0 - home
    return round(home, 4), round(away, 4)


def _logistic(value: float) -> float:
    """将任意实力差映射到 0 到 1。"""

    return 1.0 / (1.0 + exp(-value))


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def _normalise_three(
    home: float,
    draw: float,
    away: float,
) -> tuple[float, float, float]:
    """四舍五入后修正尾差，确保三个概率合计为 1。"""

    home = round(home, 4)
    draw = round(draw, 4)
    away = round(1.0 - home - draw, 4)
    return home, draw, away


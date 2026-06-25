"""概率计算测试。

作用：验证概率范围、总和和实力差方向。
设计原因：前端胜率条要求概率稳定且总和严格为 1。
交互模块：probability_calculator。
"""

import pytest

from app.predictor.probability_calculator import (
    calculate_group_probabilities,
    calculate_knockout_probabilities,
)


def test_group_probabilities_sum_to_one() -> None:
    home, draw, away = calculate_group_probabilities(8.0)

    assert home + draw + away == pytest.approx(1.0)
    assert home > away
    assert 0.16 <= draw <= 0.28


def test_knockout_probabilities_sum_to_one() -> None:
    home, away = calculate_knockout_probabilities(-10.0)

    assert home + away == pytest.approx(1.0)
    assert away > home


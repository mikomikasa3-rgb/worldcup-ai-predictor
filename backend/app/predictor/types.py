"""预测器内部数据类型。

作用：定义球队统计和算法输出，不依赖 FastAPI 或数据库写入。
设计原因：纯数据对象让算法容易测试，也方便以后替换为 Elo 或机器学习。
交互模块：statistics、simple_score_predictor、explanation_generator 和服务层。
"""

from dataclasses import dataclass


@dataclass(slots=True)
class TeamStatistics:
    """一支球队在本届世界杯已完成比赛中的统计。"""

    team_id: int
    team_name: str
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    points: int = 0
    knockout_wins: int = 0
    opponent_strength_sum: float = 0.0

    @property
    def goals_for_per_game(self) -> float:
        return self.goals_for / self.played if self.played else 0.0

    @property
    def goals_against_per_game(self) -> float:
        return self.goals_against / self.played if self.played else 0.0

    @property
    def goal_difference_per_game(self) -> float:
        return (
            (self.goals_for - self.goals_against) / self.played
            if self.played
            else 0.0
        )

    @property
    def win_rate(self) -> float:
        return self.wins / self.played if self.played else 0.0

    @property
    def points_per_game(self) -> float:
        return self.points / self.played if self.played else 0.0

    @property
    def path_strength(self) -> float:
        return (
            self.opponent_strength_sum / self.played
            if self.played
            else 0.5
        )


@dataclass(frozen=True, slots=True)
class PredictionOutput:
    """一次算法计算的完整结果。"""

    predicted_home_score: int
    predicted_away_score: int
    home_win_probability: float
    away_win_probability: float
    draw_probability: float | None
    predicted_winner_id: int | None
    reason: str
    reference_data: dict[str, object]
    model_version: str = "simple-v1"


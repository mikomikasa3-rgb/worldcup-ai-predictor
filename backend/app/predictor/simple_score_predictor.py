"""第一版可解释比分预测器。

作用：根据本届世界杯真实表现输出比分、概率、晋级球队和数据依据。
设计原因：公式简单透明，不使用训练数据或黑盒模型，适合作品集 MVP。
交互模块：TeamStatistics、概率计算器、理由生成器和 PredictionService。
"""

from app.models.match import Match
from app.models.team import Team
from app.predictor.explanation_generator import generate_explanation
from app.predictor.probability_calculator import (
    calculate_group_probabilities,
    calculate_knockout_probabilities,
)
from app.predictor.types import PredictionOutput, TeamStatistics

KNOCKOUT_STAGES = {
    "round_of_32",
    "round_of_16",
    "quarter_final",
    "semi_final",
    "final",
}


class SimpleScorePredictor:
    """使用攻防表现和比赛结果计算预测。"""

    model_version = "simple-v1"

    def predict(
        self,
        match: Match,
        home_team: Team,
        away_team: Team,
        home_stats: TeamStatistics,
        away_stats: TeamStatistics,
        tournament_average_goals: float,
    ) -> PredictionOutput:
        """生成一场比赛的预测结果。"""

        is_knockout = match.stage in KNOCKOUT_STAGES
        home_rating = self._rating(home_stats)
        away_rating = self._rating(away_stats)
        rating_difference = home_rating - away_rating
        base_goals = _clamp(tournament_average_goals / 2.0, 0.8, 2.0)

        home_expected = self._expected_goals(
            base_goals,
            home_stats,
            away_stats,
            rating_difference,
        )
        away_expected = self._expected_goals(
            base_goals,
            away_stats,
            home_stats,
            -rating_difference,
        )

        home_score = round(home_expected)
        away_score = round(away_expected)

        if is_knockout:
            home_probability, away_probability = (
                calculate_knockout_probabilities(rating_difference)
            )
            predicted_winner_id = (
                home_team.id
                if home_probability >= away_probability
                else away_team.id
            )
            # 淘汰赛必须产生晋级球队；若整数比分相同，为更高概率方加一球。
            if home_score == away_score:
                if predicted_winner_id == home_team.id:
                    home_score += 1
                else:
                    away_score += 1
            draw_probability = None
        else:
            home_probability, draw_probability, away_probability = (
                calculate_group_probabilities(rating_difference)
            )
            if home_score > away_score:
                predicted_winner_id = home_team.id
            elif away_score > home_score:
                predicted_winner_id = away_team.id
            else:
                predicted_winner_id = None

        reason = generate_explanation(
            home_stats,
            away_stats,
            home_rating,
            away_rating,
            is_knockout,
        )

        return PredictionOutput(
            predicted_home_score=home_score,
            predicted_away_score=away_score,
            home_win_probability=home_probability,
            away_win_probability=away_probability,
            draw_probability=draw_probability,
            predicted_winner_id=predicted_winner_id,
            reason=reason,
            reference_data={
                "home": self._stats_reference(home_stats, home_rating),
                "away": self._stats_reference(away_stats, away_rating),
                "calculation": {
                    "tournament_average_goals": round(
                        tournament_average_goals, 3
                    ),
                    "home_expected_goals": round(home_expected, 3),
                    "away_expected_goals": round(away_expected, 3),
                    "rating_difference": round(rating_difference, 3),
                    "stage": match.stage,
                    "probability_type": (
                        "advance" if is_knockout else "match_result"
                    ),
                },
            },
            model_version=self.model_version,
        )

    def _rating(self, stats: TeamStatistics) -> float:
        """计算透明的综合评分，默认新球队为 50 分。"""

        if stats.played == 0:
            return 50.0
        return (
            50.0
            + 12.0 * (stats.win_rate - 1 / 3)
            + 8.0 * stats.goal_difference_per_game
            + 4.0 * (stats.points_per_game - 1.0)
            + 2.0 * stats.knockout_wins
            + 3.0 * (stats.path_strength - 0.5)
        )

    def _expected_goals(
        self,
        base_goals: float,
        attacking_team: TeamStatistics,
        defending_team: TeamStatistics,
        rating_difference: float,
    ) -> float:
        """结合进攻、对手防守和评分差计算预期进球。"""

        if attacking_team.played:
            attack = attacking_team.goals_for_per_game
        else:
            attack = base_goals
        if defending_team.played:
            opponent_conceded = defending_team.goals_against_per_game
        else:
            opponent_conceded = base_goals

        expected = (
            0.40 * base_goals
            + 0.35 * attack
            + 0.25 * opponent_conceded
            + 0.015 * rating_difference
        )
        return _clamp(expected, 0.2, 3.8)

    def _stats_reference(
        self,
        stats: TeamStatistics,
        rating: float,
    ) -> dict[str, float | int | str]:
        """生成可保存到 JSONB 的球队依据。"""

        return {
            "team_id": stats.team_id,
            "team_name": stats.team_name,
            "played": stats.played,
            "wins": stats.wins,
            "draws": stats.draws,
            "losses": stats.losses,
            "goals_for": stats.goals_for,
            "goals_against": stats.goals_against,
            "goals_for_per_game": round(stats.goals_for_per_game, 3),
            "goals_against_per_game": round(
                stats.goals_against_per_game, 3
            ),
            "goal_difference_per_game": round(
                stats.goal_difference_per_game, 3
            ),
            "win_rate": round(stats.win_rate, 3),
            "points_per_game": round(stats.points_per_game, 3),
            "knockout_wins": stats.knockout_wins,
            "path_strength": round(stats.path_strength, 3),
            "rating": round(rating, 3),
        }


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


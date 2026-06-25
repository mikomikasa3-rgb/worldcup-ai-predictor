"""Repository 统一导出。"""

from app.repositories.match_repository import MatchRepository
from app.repositories.prediction_repository import PredictionRepository
from app.repositories.standing_repository import StandingRepository
from app.repositories.team_repository import TeamRepository

__all__ = [
    "MatchRepository",
    "PredictionRepository",
    "StandingRepository",
    "TeamRepository",
]


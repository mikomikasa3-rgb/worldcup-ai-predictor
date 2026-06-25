"""外部足球 API 客户端。"""

from app.data_sync.clients.base import FootballApiClient
from app.data_sync.clients.football_data import FootballDataClient

__all__ = ["FootballApiClient", "FootballDataClient"]


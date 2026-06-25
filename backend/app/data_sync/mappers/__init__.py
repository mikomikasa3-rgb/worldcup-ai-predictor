"""供应商 JSON 映射器。"""

from app.data_sync.mappers.football_data import (
    map_matches,
    map_standings,
    map_teams,
)

__all__ = ["map_matches", "map_standings", "map_teams"]


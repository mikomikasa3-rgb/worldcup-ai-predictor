"""应用配置。

作用：从环境变量读取数据库、CORS 和足球 API 配置。
设计原因：开发、测试与部署环境配置不同，敏感信息不能写入 Git。
交互模块：database.py、main.py、sync.py 和 FootballDataClient。
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """后端应用配置。"""

    app_name: str = "World Cup Score Predictor API"
    app_version: str = "0.1.0"
    debug: bool = False
    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/"
        "worldcup_predictor"
    )
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173"]
    )
    football_data_api_token: str = ""
    football_data_base_url: str = "https://api.football-data.org/v4"
    football_data_competition_code: str = "WC"
    football_data_season: int = 2026
    football_data_timeout_seconds: float = 15.0
    sync_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """缓存配置，避免每个请求重复读取环境变量。"""

    return Settings()


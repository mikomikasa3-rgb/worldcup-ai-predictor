"""足球数据 API 配置。

作用：
    从环境变量读取 API 地址、密钥、世界杯竞赛代码和赛季。

设计原因：
    密钥不能写进 Git。使用环境变量后，本地、Render 和测试环境可以提供不同
    配置，而不需要修改代码。

交互模块：
    FootballDataClient 和后续 FastAPI 应用启动配置。
"""

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True, slots=True)
class FootballDataSettings:
    """football-data.org 客户端所需配置。"""

    api_token: str
    base_url: str = "https://api.football-data.org/v4"
    competition_code: str = "WC"
    season: int = 2026
    timeout_seconds: float = 15.0

    @classmethod
    def from_env(cls) -> "FootballDataSettings":
        """从环境变量创建配置，缺少密钥时给出清晰错误。"""

        token = getenv("FOOTBALL_DATA_API_TOKEN", "").strip()
        if not token:
            raise ValueError("缺少环境变量 FOOTBALL_DATA_API_TOKEN")

        return cls(
            api_token=token,
            base_url=getenv(
                "FOOTBALL_DATA_BASE_URL",
                "https://api.football-data.org/v4",
            ).rstrip("/"),
            competition_code=getenv("FOOTBALL_DATA_COMPETITION_CODE", "WC"),
            season=int(getenv("FOOTBALL_DATA_SEASON", "2026")),
            timeout_seconds=float(getenv("FOOTBALL_DATA_TIMEOUT_SECONDS", "15")),
        )


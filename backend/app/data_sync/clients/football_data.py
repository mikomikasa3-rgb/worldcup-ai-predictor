"""football-data.org v4 客户端。

作用：
    使用 HTTP GET 请求读取世界杯球队、比赛和积分榜。

设计原因：
    HTTP 与鉴权细节集中在客户端中，Mapper 和 Service 不需要知道请求头、
    URL 或状态码。

交互模块：
    FootballDataSettings、同步异常、football-data.org API 和 DataSyncService。
"""

from typing import Any

import httpx

from app.data_sync.config import FootballDataSettings
from app.data_sync.exceptions import (
    FootballApiAuthenticationError,
    FootballApiError,
    FootballApiRateLimitError,
    FootballApiResourceUnavailableError,
)


class FootballDataClient:
    """football-data.org v4 的异步客户端。"""

    source_name = "football-data.org"

    def __init__(
        self,
        settings: FootballDataSettings,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings
        self._external_client = http_client

    async def fetch_teams(self) -> dict[str, Any]:
        """获取指定赛季的世界杯球队。"""

        return await self._get(
            f"competitions/{self.settings.competition_code}/teams",
            params={"season": self.settings.season},
        )

    async def fetch_matches(self) -> dict[str, Any]:
        """获取指定赛季的全部世界杯比赛。"""

        return await self._get(
            f"competitions/{self.settings.competition_code}/matches",
            params={"season": self.settings.season},
        )

    async def fetch_standings(self) -> dict[str, Any]:
        """获取积分榜；杯赛供应商可能返回 404。"""

        return await self._get(
            f"competitions/{self.settings.competition_code}/standings",
            params={"season": self.settings.season},
        )

    async def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """发送鉴权请求，并把常见 HTTP 错误转换为项目异常。"""

        headers = {"X-Auth-Token": self.settings.api_token}

        try:
            if self._external_client is not None:
                response = await self._external_client.get(
                    path,
                    params=params,
                    headers=headers,
                )
            else:
                async with httpx.AsyncClient(
                    base_url=self.settings.base_url,
                    timeout=self.settings.timeout_seconds,
                ) as client:
                    response = await client.get(path, params=params, headers=headers)
        except httpx.RequestError as exc:
            raise FootballApiError(f"足球 API 网络请求失败：{exc}") from exc

        if response.status_code in {401, 403}:
            raise FootballApiAuthenticationError("足球 API 密钥无效或无访问权限")
        if response.status_code == 404:
            raise FootballApiResourceUnavailableError(
                f"足球 API 未提供资源：{path}"
            )
        if response.status_code == 429:
            raise FootballApiRateLimitError("足球 API 请求过于频繁，请稍后重试")

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise FootballApiError(
                f"足球 API 返回错误状态 {response.status_code}"
            ) from exc

        payload = response.json()
        if not isinstance(payload, dict):
            raise FootballApiError("足球 API 返回的数据不是 JSON 对象")
        return payload


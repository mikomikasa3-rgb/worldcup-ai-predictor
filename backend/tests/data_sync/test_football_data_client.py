"""使用 MockTransport 验证 HTTP 客户端，不消耗真实 API 配额。"""

import asyncio

import httpx
import pytest

from app.data_sync.clients.football_data import FootballDataClient
from app.data_sync.config import FootballDataSettings
from app.data_sync.exceptions import FootballApiResourceUnavailableError


def test_fetch_matches_sends_auth_header() -> None:
    async def run_test() -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.headers["X-Auth-Token"] == "test-token"
            assert request.url.path == "/v4/competitions/WC/matches"
            assert request.url.params["season"] == "2026"
            return httpx.Response(200, json={"matches": []})

        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(
            base_url="https://api.example.com/v4",
            transport=transport,
        ) as http_client:
            client = FootballDataClient(
                FootballDataSettings(api_token="test-token"),
                http_client=http_client,
            )
            assert await client.fetch_matches() == {"matches": []}

    asyncio.run(run_test())


def test_standings_404_becomes_resource_unavailable() -> None:
    async def run_test() -> None:
        transport = httpx.MockTransport(
            lambda request: httpx.Response(404, json={"message": "not found"})
        )
        async with httpx.AsyncClient(
            base_url="https://api.example.com/v4",
            transport=transport,
        ) as http_client:
            client = FootballDataClient(
                FootballDataSettings(api_token="test-token"),
                http_client=http_client,
            )
            with pytest.raises(FootballApiResourceUnavailableError):
                await client.fetch_standings()

    asyncio.run(run_test())


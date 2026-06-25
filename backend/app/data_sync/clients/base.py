"""足球 API 客户端协议。

作用：
    规定任何数据供应商客户端必须提供的三个读取方法。

设计原因：
    DataSyncService 依赖这个简单接口，而不是依赖 football-data.org 的具体类。
    测试可以传入 Fake Client，也方便未来更换供应商。

交互模块：
    FootballDataClient、DataSyncService 和测试 Fake Client。
"""

from typing import Any, Protocol


class FootballApiClient(Protocol):
    """外部足球 API 客户端应实现的最小接口。"""

    source_name: str

    async def fetch_teams(self) -> dict[str, Any]:
        """获取世界杯球队原始数据。"""

    async def fetch_matches(self) -> dict[str, Any]:
        """获取世界杯赛程、比分和状态原始数据。"""

    async def fetch_standings(self) -> dict[str, Any]:
        """获取世界杯积分榜原始数据。"""


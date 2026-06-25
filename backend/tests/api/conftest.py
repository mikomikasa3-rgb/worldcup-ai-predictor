"""API 测试公共配置。

作用：创建 TestClient，并用空的 Fake Session 替代真实 PostgreSQL。
设计原因：路由测试不应依赖开发者本机数据库是否启动。
交互模块：app.main、get_session 和各 Repository 的 monkeypatch。
"""

from collections.abc import AsyncIterator, Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.db.database import get_session
from app.main import app


async def fake_session() -> AsyncIterator[Any]:
    """提供一个由测试方法替换 Repository 后即可使用的占位 Session。"""

    yield object()


@pytest.fixture
def client() -> Iterator[TestClient]:
    """创建不连接真实数据库的 API 客户端。"""

    app.dependency_overrides[get_session] = fake_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


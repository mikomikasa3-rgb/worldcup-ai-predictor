"""系统入口与 OpenAPI 测试。

作用：验证健康检查、文档和关键路径已注册。
设计原因：无需数据库即可确认 FastAPI 应用可启动。
交互模块：main.py 和总路由。
"""

from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_openapi_contains_required_routes(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]

    assert "/teams" in paths
    assert "/matches" in paths
    assert "/matches/live" in paths
    assert "/matches/{match_id}" in paths
    assert "/standings" in paths
    assert "/knockout" in paths
    assert "/predictions" in paths
    assert "/predictions/{match_id}" in paths
    assert "/sync/matches" in paths


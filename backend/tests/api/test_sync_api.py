"""手动同步接口测试。

作用：验证未配置 API Token 时返回明确错误。
设计原因：配置错误应在发起网络请求前被发现。
交互模块：sync 路由和 Settings。
"""

from fastapi.testclient import TestClient

from app.api import sync


def test_sync_without_token_returns_503(
    client: TestClient,
    monkeypatch,
) -> None:
    settings = sync.get_settings()
    monkeypatch.setattr(settings, "football_data_api_token", "")

    response = client.post("/sync/matches")

    assert response.status_code == 503
    assert "FOOTBALL_DATA_API_TOKEN" in response.json()["detail"]



def test_prediction_sync_updates_predictions(
    client: TestClient,
    monkeypatch,
) -> None:
    async def fake_update_predictions(self):
        from app.services.prediction_service import PredictionUpdateResult

        return PredictionUpdateResult(
            records_processed=3,
            model_version="simple-v1",
            data_version="test-data",
            message="已更新 3 场未来比赛预测",
        )

    monkeypatch.setattr(
        sync.PredictionService,
        "update_predictions",
        fake_update_predictions,
    )

    response = client.post("/sync/predictions")

    assert response.status_code == 200
    assert response.json()["sync_type"] == "predictions"
    assert response.json()["records_processed"] == 3

def test_sync_rejects_invalid_api_key(
    client: TestClient,
    monkeypatch,
) -> None:
    settings = sync.get_settings()
    monkeypatch.setattr(settings, "sync_api_key", "expected-secret")

    response = client.post("/sync/predictions")

    assert response.status_code == 401
    assert response.json()["detail"] == "同步 API 密钥无效"
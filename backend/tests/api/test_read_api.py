"""只读业务接口测试。

作用：验证球队列表、比赛 404、预测 404 和空淘汰赛结构。
设计原因：通过 monkeypatch 隔离数据库，只测试 HTTP 行为和响应格式。
交互模块：teams、matches、predictions、knockout 路由及 Repositories。
"""

from fastapi.testclient import TestClient

from app.models.team import Team
from app.repositories.match_repository import MatchRepository
from app.repositories.prediction_repository import PredictionRepository
from app.repositories.team_repository import TeamRepository


def test_get_teams(client: TestClient, monkeypatch) -> None:
    async def fake_list_all(self, group_name=None):
        return [
            Team(
                id=1,
                source_api="test",
                external_id="1",
                name="Example",
                country_code="EXA",
                group_name="A",
            )
        ]

    monkeypatch.setattr(TeamRepository, "list_all", fake_list_all)

    response = client.get("/teams?group=A")

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Example"


def test_missing_match_returns_404(client: TestClient, monkeypatch) -> None:
    async def fake_get_by_id(self, match_id):
        return None

    monkeypatch.setattr(MatchRepository, "get_by_id", fake_get_by_id)

    response = client.get("/matches/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "比赛不存在"


def test_missing_prediction_returns_404(
    client: TestClient,
    monkeypatch,
) -> None:
    async def fake_get_by_match_id(self, match_id):
        return None

    monkeypatch.setattr(
        PredictionRepository,
        "get_by_match_id",
        fake_get_by_match_id,
    )

    response = client.get("/predictions/999")

    assert response.status_code == 404


def test_empty_knockout_still_returns_five_stages(
    client: TestClient,
    monkeypatch,
) -> None:
    async def fake_list_knockout(self):
        return []

    monkeypatch.setattr(MatchRepository, "list_knockout", fake_list_knockout)

    response = client.get("/knockout")

    assert response.status_code == 200
    assert len(response.json()) == 5
    assert response.json()[0]["stage"] == "round_of_32"
    assert response.json()[-1]["stage"] == "final"


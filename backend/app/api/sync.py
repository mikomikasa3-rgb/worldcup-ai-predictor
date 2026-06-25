"""手动数据同步 REST API。

作用：从外部 API 同步球队、比赛和积分榜到 PostgreSQL。
设计原因：MVP 先提供可控的手动触发，定时任务留到部署阶段。
交互模块：Settings、FootballDataClient、DataSyncService 和 SyncResponse。
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.data_sync.clients.football_data import FootballDataClient
from app.data_sync.config import FootballDataSettings
from app.data_sync.exceptions import FootballApiError
from app.data_sync.service import DataSyncService
from app.db.database import get_session
from app.models.enums import SyncType
from app.schemas.sync_schema import SyncResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/sync", tags=["Data Sync"])


def require_sync_api_key(
    x_sync_api_key: Annotated[str | None, Header()] = None,
) -> None:
    """生产环境配置密钥后，保护消耗配额和写数据库的同步接口。"""

    expected_key = get_settings().sync_api_key
    if expected_key and x_sync_api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="同步 API 密钥无效",
        )


@router.post("/matches", response_model=SyncResponse)
async def sync_matches(
    session: Annotated[AsyncSession, Depends(get_session)],
    _: Annotated[None, Depends(require_sync_api_key)],
) -> SyncResponse:
    """先同步球队，再同步比赛数据。"""

    settings = get_settings()
    if not settings.football_data_api_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="尚未配置 FOOTBALL_DATA_API_TOKEN",
        )

    client = FootballDataClient(
        FootballDataSettings(
            api_token=settings.football_data_api_token,
            base_url=settings.football_data_base_url,
            competition_code=settings.football_data_competition_code,
            season=settings.football_data_season,
            timeout_seconds=settings.football_data_timeout_seconds,
        )
    )
    service = DataSyncService(session, client)

    try:
        await service.sync_teams()
        result = await service.sync_matches()
    except FootballApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    return SyncResponse(
        sync_type=result.sync_type,
        source_api=result.source_api,
        records_processed=result.records_processed,
        message=result.message,
    )


@router.post("/standings", response_model=SyncResponse)
async def sync_standings(
    session: Annotated[AsyncSession, Depends(get_session)],
    _: Annotated[None, Depends(require_sync_api_key)],
) -> SyncResponse:
    """同步官方积分榜，不可用时本地计算。"""

    settings = get_settings()
    if not settings.football_data_api_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="尚未配置 FOOTBALL_DATA_API_TOKEN",
        )

    client = FootballDataClient(
        FootballDataSettings(
            api_token=settings.football_data_api_token,
            base_url=settings.football_data_base_url,
            competition_code=settings.football_data_competition_code,
            season=settings.football_data_season,
            timeout_seconds=settings.football_data_timeout_seconds,
        )
    )
    try:
        result = await DataSyncService(session, client).sync_standings()
    except FootballApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    return SyncResponse(
        sync_type=result.sync_type,
        source_api=result.source_api,
        records_processed=result.records_processed,
        message=result.message,
    )


@router.post("/predictions", response_model=SyncResponse)
async def sync_predictions(
    session: Annotated[AsyncSession, Depends(get_session)],
    _: Annotated[None, Depends(require_sync_api_key)],
) -> SyncResponse:
    """根据数据库中的真实比赛数据更新未来比赛预测。"""

    result = await PredictionService(session).update_predictions()
    return SyncResponse(
        sync_type=SyncType.PREDICTIONS,
        source_api="internal-predictor",
        records_processed=result.records_processed,
        message=(
            f"{result.message}；模型 {result.model_version}；"
            f"数据版本 {result.data_version}"
        ),
    )
"""外部数据同步日志模型。

作用：
    记录每次同步的来源、类型、状态、时间和结果信息。

设计原因：
    第三方 API 可能超时、限流或返回异常数据。同步日志能帮助定位问题，也能
    让管理员知道数据库中的数据最后一次是否同步成功。

交互模块：
    后续 DataSyncService、同步 API 和运维监控。
"""

from datetime import datetime

from sqlalchemy import DateTime, Enum, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import SyncStatus, SyncType


class SyncLog(Base):
    """一次外部足球数据同步任务。"""

    __tablename__ = "sync_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_api: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    sync_type: Mapped[SyncType] = mapped_column(
        Enum(
            SyncType,
            name="sync_type",
            native_enum=False,
            values_callable=lambda enum_class: [item.value for item in enum_class],
        ),
        nullable=False,
        index=True,
    )
    status: Mapped[SyncStatus] = mapped_column(
        Enum(
            SyncStatus,
            name="sync_status",
            native_enum=False,
            values_callable=lambda enum_class: [item.value for item in enum_class],
        ),
        nullable=False,
        index=True,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    records_processed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    message: Mapped[str | None] = mapped_column(Text)


"""数据同步 API Schema。

作用：返回同步类型、来源、处理数量和提示信息。
设计原因：管理端可明确知道一次手动同步做了什么。
交互模块：DataSyncService 和 sync 路由。
"""

from pydantic import BaseModel

from app.models.enums import SyncType


class SyncResponse(BaseModel):
    """一次同步结果。"""

    sync_type: SyncType
    source_api: str
    records_processed: int
    message: str


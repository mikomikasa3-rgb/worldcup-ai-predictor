"""外部足球数据同步模块。

作用：
    从第三方足球 API 获取数据，将其转换为项目内部格式并保存到 PostgreSQL。

设计原因：
    预测器和前端不应该理解第三方 API 的字段名称。供应商变化时，主要修改
    clients 和 mappers，不影响数据库模型及预测算法。

交互模块：
    外部足球 API、SQLAlchemy Models，以及后续同步接口。
"""

from app.data_sync.service import DataSyncService

__all__ = ["DataSyncService"]


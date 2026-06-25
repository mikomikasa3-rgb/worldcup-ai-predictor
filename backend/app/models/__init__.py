"""SQLAlchemy 模型统一导出。

作用：
    让 Alembic 和其他模块只需导入 ``app.models`` 就能注册全部数据表。

设计原因：
    如果模型没有被 Python 导入，Base.metadata 可能找不到对应的数据表。

交互模块：
    app.db.base、Alembic，以及后续 repositories。
"""

from app.models.match import Match
from app.models.prediction import Prediction
from app.models.standing import Standing
from app.models.sync_log import SyncLog
from app.models.team import Team

__all__ = ["Match", "Prediction", "Standing", "SyncLog", "Team"]


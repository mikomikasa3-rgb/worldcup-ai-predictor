"""数据库模型使用的枚举。

作用：
    统一比赛状态和同步任务状态，避免代码中出现不同拼写。

设计原因：
    外部 API 的状态名称可能不同，data_sync 模块会把它们映射为这里的内部值。

交互模块：
    match.py、sync_log.py，以及后续 data_sync 映射器和 API Schema。
"""

from enum import Enum


class MatchStatus(str, Enum):
    """系统内部统一使用的比赛状态。"""

    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"


class SyncStatus(str, Enum):
    """一次外部数据同步任务的执行状态。"""

    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class SyncType(str, Enum):
    """同步任务的数据类型。"""

    TEAMS = "teams"
    MATCHES = "matches"
    STANDINGS = "standings"
    KNOCKOUT = "knockout"
    PREDICTIONS = "predictions"
    FULL = "full"


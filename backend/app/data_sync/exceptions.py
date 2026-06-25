"""数据同步异常。

作用：
    将网络错误、鉴权错误、限流和资源不可用区分开。

设计原因：
    Service 可以针对 standings 404 使用本地计算，同时让其他错误正常失败并
    写入同步日志。

交互模块：
    FootballDataClient 和 DataSyncService。
"""


class FootballApiError(RuntimeError):
    """第三方足球 API 调用失败。"""


class FootballApiAuthenticationError(FootballApiError):
    """API Token 无效或无权访问资源。"""


class FootballApiRateLimitError(FootballApiError):
    """API 请求超过供应商速率限制。"""


class FootballApiResourceUnavailableError(FootballApiError):
    """供应商未提供某项资源，例如杯赛积分榜。"""


"""通用 API Schema。

作用：定义健康检查和简单消息响应。
设计原因：统一返回格式，避免各路由重复定义。
交互模块：main.py 和 API 路由。
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """健康检查响应。"""

    status: str
    service: str
    version: str


class MessageResponse(BaseModel):
    """通用消息响应。"""

    message: str


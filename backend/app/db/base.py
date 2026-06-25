"""SQLAlchemy 模型的统一基类。

作用：
    提供所有数据库模型共同继承的 DeclarativeBase。

设计原因：
    Alembic 需要通过 Base.metadata 找到全部数据表；统一基类也能避免每个
    模型重复创建 metadata。

交互模块：
    app.models 中的全部模型，以及后续的 Alembic 迁移配置。
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """项目中所有 SQLAlchemy 模型的父类。"""

    pass


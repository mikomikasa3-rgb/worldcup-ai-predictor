# 数据库 Schema 目录

## 文件作用

本目录将在后续保存数据库初始化说明或由模型生成的结构文件。

## 为什么这样设计

SQLAlchemy Models 是当前数据库结构的主要来源，Alembic 负责数据库版本迁移。
这里保留面向开发者和部署环境的数据库说明，避免手写 SQL 与 ORM 模型不一致。

## 与哪些文件交互

- SQLAlchemy Models：`backend/app/models/`
- ER 设计：`docs/diagrams/database-er.md`
- Alembic 迁移：`backend/alembic/versions/`


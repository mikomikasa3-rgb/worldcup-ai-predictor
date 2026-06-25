#!/bin/sh
# 作用：初始化缺失数据表并启动 FastAPI。
# 设计：任何一步失败都停止容器，避免服务在数据库不可用时假装正常。
# 交互：app.db.init_db、Uvicorn、PORT 环境变量。
set -eu

python -m app.db.init_db
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"

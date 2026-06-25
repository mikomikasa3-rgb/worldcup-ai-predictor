# 作用：构建 FastAPI 生产镜像。
# 设计：使用轻量 Python 镜像，非 root 用户运行；启动时创建缺失表后启动 Uvicorn。
# 交互：backend/requirements.txt、app.db.init_db、app.main。
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/backend

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --upgrade pip \
    && pip install -r /app/backend/requirements.txt

COPY backend /app/backend
COPY docker/backend/start.sh /app/start.sh

RUN chmod +x /app/start.sh \
    && addgroup --system app \
    && adduser --system --ingroup app app \
    && chown -R app:app /app

USER app

EXPOSE 8000

CMD ["/app/start.sh"]

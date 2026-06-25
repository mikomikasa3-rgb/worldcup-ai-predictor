# FastAPI 后端接口

## 文件作用

本文档说明第四步完成的 REST API、分层结构、启动方法和错误行为。

## 为什么这样设计

后端采用 Router → Repository/Service → PostgreSQL 的简单分层。Router 不直接
编写 SQL，Repository 不处理 HTTP，便于大二学生逐层理解和测试。

## 与哪些文件交互

- 应用入口：`backend/app/main.py`
- 路由：`backend/app/api/`
- Schema：`backend/app/schemas/`
- 查询：`backend/app/repositories/`
- 服务：`backend/app/services/`
- 数据同步：`backend/app/data_sync/`

## 请求流程

```mermaid
sequenceDiagram
    participant F as React 前端
    participant R as FastAPI Router
    participant D as Dependency
    participant Repo as Repository
    participant DB as PostgreSQL

    F->>R: GET /matches/10
    R->>D: 获取 AsyncSession
    D-->>R: 请求级 Session
    R->>Repo: get_by_id(10)
    Repo->>DB: SELECT 比赛、球队、预测
    DB-->>Repo: ORM 对象
    Repo-->>R: Match
    R-->>F: Pydantic JSON
```

## 启动步骤

在 `backend` 目录的上一级执行：

```powershell
$env:PYTHONPATH="backend"
python -m app.db.init_db
python -m uvicorn app.main:app --app-dir backend --reload
```

访问：

- API 首页：`http://127.0.0.1:8000/`
- Swagger：`http://127.0.0.1:8000/docs`
- ReDoc：`http://127.0.0.1:8000/redoc`

运行前需要启动 PostgreSQL，并正确设置 `DATABASE_URL`。

## API 一览

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| GET | `/` | 健康检查 |
| GET | `/teams` | 获取球队，可用 `group=A` 筛选 |
| GET | `/matches` | 获取赛程，可筛选状态、阶段和小组 |
| GET | `/matches/live` | 获取实时比赛 |
| GET | `/matches/{match_id}` | 获取比赛详情和已有预测 |
| GET | `/standings` | 获取积分榜，可按小组筛选 |
| GET | `/knockout` | 获取五个淘汰赛阶段 |
| GET | `/predictions` | 获取全部当前预测 |
| GET | `/predictions/{match_id}` | 获取单场预测 |
| POST | `/sync/matches` | 手动同步球队与比赛 |
| POST | `/sync/standings` | 同步或本地计算积分榜 |
| POST | `/sync/predictions` | 根据真实比赛数据更新未来比赛预测 |

## 比赛筛选示例

```http
GET /matches?status=finished&stage=group&group=A&limit=50&offset=0
```

参数：

- `status`：`scheduled`、`live`、`finished`、`postponed`、`cancelled`
- `stage`：如 `group`、`round_of_32`
- `group`：如 `A`
- `limit`：1 到 500
- `offset`：大于等于 0

## 淘汰赛响应结构

`/knockout` 总是返回：

1. Round of 32
2. Round of 16
3. Quarter Final
4. Semi Final
5. Final

尚未产生的阶段使用空 `matches`，前端仍可绘制完整树状图。

## 同步接口鉴权

生产环境配置 `SYNC_API_KEY` 后，调用三个 `POST /sync/*` 接口必须发送：

```http
X-Sync-API-Key: your-secret
```

## 常见状态码

| 状态码 | 含义 |
| --- | --- |
| 200 | 查询或同步成功 |
| 401 | 同步 API 密钥无效 |
| 404 | 比赛或预测不存在 |
| 422 | 查询参数格式错误 |

| 502 | 外部足球 API 请求失败 |
| 503 | 未配置足球 API Token |

## 本步骤边界

第五步已实现预测公式、概率计算、解释生成和预测更新。详细公式见
`docs/architecture/prediction-algorithm.md`。


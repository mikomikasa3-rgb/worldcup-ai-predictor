# World Cup Score Predictor

一个可真正运行的 2026 世界杯数据与比分预测平台。系统从外部足球 API 同步球队、赛程、实时比分和比赛结果，先保存到 PostgreSQL，再由可解释算法生成后续比赛的预测比分、胜率、晋级球队和中文理由。

> 大学作品集项目。预测只表示统计倾向，不构成投注建议。

## 功能

- 今日比赛、即将开赛与实时比分
- 48 支球队与 12 个小组积分榜
- 小组赛和淘汰赛完整赛程
- Round of 32 至 Final 淘汰赛路径
- 真实比分与系统预测同屏展示
- 主胜、平局、客胜或淘汰赛晋级概率
- 可解释预测理由和结构化参考数据
- 外部 API 数据同步与同步日志
- Docker Compose 本地一键运行
- Vercel + Render + Supabase 云部署

MVP 暂不包含用户注册、登录、手动竞猜、排行榜、评论和新闻。这些功能计划放入 V2。

## 技术栈

| 层级 | 技术 |
| --- | --- |
| 前端 | React 19、Vite、TypeScript、TailwindCSS、React Router、Axios |
| 后端 | Python、FastAPI、Pydantic |
| 数据库 | PostgreSQL、SQLAlchemy 2 Async |
| 数据源 | football-data.org v4 |
| 测试 | pytest、FastAPI TestClient、ESLint、TypeScript |
| 部署 | Docker、Docker Compose、Vercel、Render、Supabase |

## 系统架构

```mermaid
flowchart LR
    External["外部足球 API"] --> Sync["data_sync"]
    Sync --> DB["PostgreSQL"]
    DB --> Services["Repositories / Services"]
    Services --> Predictor["Simple V1 Predictor"]
    Predictor --> DB
    Services --> API["FastAPI REST API"]
    API --> Frontend["React Frontend"]
```

核心原则：预测算法不读取前端输入，也不直接调用外部 API。所有数据必须先同步到 PostgreSQL。

## 项目结构

```text
worldcup-predictor/
├── frontend/                 # React 前端
├── backend/                  # FastAPI、同步服务与预测算法
├── database/                 # 数据库说明和种子目录
├── docs/                     # 架构、API、部署和协作文档
├── docker/                   # 前后端 Dockerfile 与 Nginx
├── .github/                  # CI、Issue 和 PR 模板
├── docker-compose.yml
├── render.yaml
└── README.md
```

## 快速开始：Docker Compose

要求：Docker Desktop 与 Docker Compose。

```powershell
git clone https://github.com/mikomikasa3-rgb/worldcup-ai-predictor.git
cd worldcup-ai-predictor
Copy-Item .env.example .env
```

编辑 `.env`，至少填写：

```env
FOOTBALL_DATA_API_TOKEN=你的_token
SYNC_API_KEY=一个足够长的随机字符串
POSTGRES_PASSWORD=本地数据库密码
```

启动：

```powershell
docker compose up --build
```

访问：

- 前端：http://localhost:8080
- Swagger：http://localhost:8000/docs
- 后端健康检查：http://localhost:8000/

首次同步：

```powershell
$headers = @{ "X-Sync-API-Key" = "你的_SYNC_API_KEY" }
Invoke-RestMethod -Method Post -Uri http://localhost:8000/sync/matches -Headers $headers
Invoke-RestMethod -Method Post -Uri http://localhost:8000/sync/standings -Headers $headers
Invoke-RestMethod -Method Post -Uri http://localhost:8000/sync/predictions -Headers $headers
```

停止服务：

```powershell
docker compose down
```

如需连数据库数据一起删除：

```powershell
docker compose down --volumes
```

## 本地开发

### 后端

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
$env:PYTHONPATH="backend"
python -m app.db.init_db
python -m uvicorn app.main:app --app-dir backend --reload
```

### 前端

```powershell
cd frontend
npm ci
npm run dev
```

Vite 开发服务器会把 `/api` 代理到 `http://127.0.0.1:8000`。

## API

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| GET | `/teams` | 获取所有球队 |
| GET | `/matches` | 获取全部比赛 |
| GET | `/matches/live` | 获取实时比分 |
| GET | `/matches/{match_id}` | 获取比赛详情 |
| GET | `/standings` | 获取积分榜 |
| GET | `/knockout` | 获取淘汰赛对阵 |
| GET | `/predictions` | 获取全部预测 |
| GET | `/predictions/{match_id}` | 获取单场预测 |
| POST | `/sync/matches` | 同步球队和比赛 |
| POST | `/sync/standings` | 同步或计算积分榜 |
| POST | `/sync/predictions` | 更新未来比赛预测 |

生产环境的同步接口使用 `X-Sync-API-Key` 请求头保护。

完整说明：[后端 API 文档](docs/api/backend-api.md)

## Simple V1 预测算法

算法读取本届世界杯已完成比赛，统计：

- 场均进球、场均失球和场均净胜球
- 胜率与场均积分
- 淘汰赛胜场
- 晋级路径强度

之后计算综合评分、预期进球和 Logistic 概率。小组赛返回主胜、平局、客胜概率；淘汰赛返回双方晋级概率，并保证产生预测晋级球队。

详细公式：[预测算法说明](docs/architecture/prediction-algorithm.md)

## 测试

```powershell
$env:PYTHONPATH="backend"
python -m pytest backend\tests -q -p no:cacheprovider

cd frontend
npm run lint
npm run build
```

## 云部署

推荐组合：

- 前端：Vercel
- 后端：Render
- 数据库：Supabase PostgreSQL

详细步骤：[部署指南](docs/deployment/cloud-deployment.md)

## 项目截图

截图将在部署完成后放入 [`docs/screenshots`](docs/screenshots/README.md)：

- 首页
- 实时比分
- 积分榜
- 淘汰赛树
- 比赛详情与预测理由

## 文档

- [项目架构](docs/architecture/README.md)
- [数据库 ER 图](docs/diagrams/database-er.md)
- [数据同步设计](docs/api/data-sync.md)
- [FastAPI 接口](docs/api/backend-api.md)
- [React 前端架构](docs/architecture/frontend.md)
- [GitHub 上传与协作](docs/github/open-source-guide.md)

## 路线图

- V1：数据同步、比分、赛程、积分榜、淘汰赛、可解释预测
- V1.1：Alembic 正式迁移、定时同步、缓存与监控
- V2：用户系统、个人预测、排行榜、评论与社区
- V3：Elo、Poisson、球员信息和机器学习模型

## 贡献

欢迎提交 Issue 和 Pull Request。请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

[MIT License](LICENSE)

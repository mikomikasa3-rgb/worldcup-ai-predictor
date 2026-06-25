# Vercel、Render 与 Supabase 部署指南

## 文件作用

指导开发者把前端部署到 Vercel、后端部署到 Render、PostgreSQL 部署到 Supabase。

## 一、Supabase PostgreSQL

1. 创建 Supabase Project。
2. 打开 **Connect**，取得 PostgreSQL 连接字符串。
3. Render 若支持 IPv6，可使用 Direct connection。
4. Render 需要 IPv4 时，使用 **Session Pooler**；长期运行的 FastAPI 服务不要优先使用 Transaction Pooler。
5. 将 URL 改成 SQLAlchemy asyncpg 格式：

```text
postgresql+asyncpg://postgres.PROJECT_REF:PASSWORD@HOST:5432/postgres?ssl=require
```

如果密码包含 `@`、`:`、`/` 等字符，需要进行 URL 编码。

不要把连接字符串提交到 GitHub。

## 二、Render FastAPI

仓库已经提供根目录 `render.yaml`。

1. 将项目推送到 GitHub。
2. Render 选择 **New → Blueprint**。
3. 连接 GitHub 仓库并应用 Blueprint。
4. 设置：

```env
DATABASE_URL=Supabase asyncpg 连接字符串
FOOTBALL_DATA_API_TOKEN=football-data.org Token
CORS_ORIGINS=["https://你的前端.vercel.app"]
```

`SYNC_API_KEY` 由 Blueprint 自动生成。请在 Render 环境变量中复制并妥善保存，用于手动或定时同步。

后端容器会执行：

```text
python -m app.db.init_db
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

部署完成后检查：

```text
https://你的后端.onrender.com/
https://你的后端.onrender.com/docs
```

注意：`create_all` 适合当前 MVP。数据库结构开始频繁变化后，应升级为 Alembic Migration。

## 三、Vercel React

1. Vercel 导入同一个 GitHub 仓库。
2. Root Directory 选择 `frontend`。
3. Framework Preset 选择 Vite。
4. Build Command：`npm run build`
5. Output Directory：`dist`
6. 添加环境变量：

```env
VITE_API_BASE_URL=https://你的后端.onrender.com
```

7. 部署。

`frontend/vercel.json` 会将 SPA 深链接回退到 `index.html`，因此刷新 `/matches/1` 不会出现 404。

部署后把 Vercel 正式域名写回 Render：

```env
CORS_ORIGINS=["https://你的项目.vercel.app"]
```

然后重新部署后端。

## 四、首次数据同步

```powershell
$api = "https://你的后端.onrender.com"
$headers = @{ "X-Sync-API-Key" = "Render 中的 SYNC_API_KEY" }

Invoke-RestMethod -Method Post -Uri "$api/sync/matches" -Headers $headers
Invoke-RestMethod -Method Post -Uri "$api/sync/standings" -Headers $headers
Invoke-RestMethod -Method Post -Uri "$api/sync/predictions" -Headers $headers
```

正确顺序是比赛 → 积分榜 → 预测。

## 五、自动同步

仓库中的 `.github/workflows/sync-data.yml` 支持手动触发和定时执行。

在 GitHub Repository Secrets 添加：

- `DEPLOYED_API_URL`
- `SYNC_API_KEY`

足球 API 免费套餐通常有请求频率限制。调整 Cron 前先确认供应商套餐，不要做分钟级轮询。

## 六、部署检查

- `/` 返回 `status: ok`
- `/docs` 可以打开
- `/teams` 能返回球队
- `/matches` 能返回赛程
- Vercel 前端无 CORS 报错
- 刷新任意 React Router 路径不出现 404
- GitHub Actions CI 通过

## 七、常见问题

### Render 无法连接 Supabase

- 检查是否选择了适合 Render 网络的连接方式。
- 检查密码 URL 编码。
- 检查 URL 是否以 `postgresql+asyncpg://` 开头。

### Vercel 页面能开但没有数据

- 检查 `VITE_API_BASE_URL` 是否是 Render 完整地址。
- 修改 Vite 环境变量后必须重新部署，因为变量会在构建时写入前端。
- 检查 Render `CORS_ORIGINS`。

### Render 启动失败

- 查看部署日志中的数据库连接错误。
- 确认 `DATABASE_URL`、`PORT` 和 Dockerfile 路径。
- Supabase 项目暂停时先恢复项目。

## 官方资料

- Vercel Vite：https://vercel.com/docs/frameworks/frontend/vite
- Render FastAPI：https://render.com/docs/deploy-fastapi
- Render Blueprint：https://render.com/docs/blueprint-spec
- Supabase 连接：https://supabase.com/docs/guides/database/connecting-to-postgres

## 数据流

```mermaid
flowchart LR
    User["全球用户"] --> Vercel["Vercel React"]
    Vercel --> Render["Render FastAPI"]
    Render --> Supabase["Supabase PostgreSQL"]
    GitHub["GitHub Actions"] --> Render
    Render --> Football["football-data.org"]
```

## 推荐学习顺序

1. 先用 Docker Compose 理解三个服务如何通信。
2. 学习环境变量和敏感信息保护。
3. 部署 Supabase，理解连接字符串。
4. 部署 Render，检查健康检查和日志。
5. 部署 Vercel，理解构建期环境变量与 CORS。
6. 最后启用 GitHub Actions 定时同步。
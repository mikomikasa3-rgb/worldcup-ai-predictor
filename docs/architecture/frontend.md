# React 前端架构

## 文件作用

本文档说明第六步的页面、组件、请求层、路由和视觉设计。

## 为什么这样设计

前端以“真实比分 + 系统预测”为核心，不使用复杂状态管理库。每个页面直接调用
小型 API Service，配合 `useApi` 管理加载和错误状态，适合大二学生理解。

## 与哪些文件交互

- 页面：`frontend/src/pages/`
- 组件：`frontend/src/components/`
- 请求：`frontend/src/services/`
- 类型：`frontend/src/types/api.ts`
- 后端：FastAPI REST API

## 页面结构

| 路径 | 页面 | 主要内容 |
| --- | --- | --- |
| `/` | HomePage | 今日比赛、概览、模型说明 |
| `/schedule` | SchedulePage | 全部赛程与阶段筛选 |
| `/live` | LiveScorePage | 进行中比赛 |
| `/standings` | StandingsPage | 十二组积分榜 |
| `/knockout` | KnockoutPage | 五轮淘汰赛树 |
| `/predictions` | PredictionsPage | 全部系统预测 |
| `/matches/:id` | MatchDetailPage | 比分、概率、理由、参考数据 |

## 数据流

```mermaid
flowchart LR
    A["React Page"] --> B["useApi Hook"]
    B --> C["Axios Service"]
    C --> D["FastAPI"]
    D --> E["PostgreSQL"]
    C --> B
    B --> F["UI Components"]
```

## 组件职责

- `MatchCard`：同时显示真实比分和预测比分。
- `PredictionCard`：显示概率、预测理由和模型版本。
- `ProbabilityBar`：将主胜、平局、客胜概率可视化。
- `StandingsTable`：显示一组积分榜。
- `KnockoutBracket`：按五列展示晋级路径。
- `AsyncState`：处理加载、错误和空数据。

## 为什么不用 Redux

当前 MVP 没有登录、购物车或复杂跨页面编辑状态。API 数据只在对应页面读取，
React 自带状态已经足够。过早加入 Redux 会增加理解成本。

## 本地运行

```powershell
cd frontend
npm install
npm run dev
```

Vite 将 `/api` 请求代理到 `http://127.0.0.1:8000`。

生产构建：

```powershell
npm run build
```

## 环境变量

```env
VITE_API_BASE_URL=/api
```

部署到 Vercel 时可填写 Render 后端完整地址，例如：

```env
VITE_API_BASE_URL=https://your-api.onrender.com
```

## 推荐学习顺序

1. `types/api.ts`
2. `services/http.ts`
3. `hooks/useApi.ts`
4. `components/matches/MatchCard.tsx`
5. `pages/SchedulePage.tsx`
6. `router/index.tsx`
7. `pages/MatchDetailPage.tsx`


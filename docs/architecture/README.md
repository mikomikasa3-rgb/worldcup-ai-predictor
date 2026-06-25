# World Cup Score Predictor：项目架构

## 文件作用

本文档记录 MVP 的模块边界、目录用途和数据流，帮助开发者在编写代码前理解整个系统。

## 为什么这样设计

项目采用简单的分层结构，让外部 API、数据库、预测算法和前端彼此分开。这样更容易测试，也方便以后更换足球数据供应商或升级预测算法。

## 与哪些文件交互

本文档不参与程序运行。后续会与 `backend/app`、`frontend/src`、`database` 和 `docker` 中的实现保持一致。

## MVP 范围

MVP 只包含：

- 外部足球 API 数据同步
- 球队、赛程和实时比分展示
- 小组积分榜
- 淘汰赛对阵
- 系统自动比分预测
- 比赛详情与预测理由

用户注册、登录、手动预测、排行榜、评论和新闻系统留到 V2。

## 系统模块

| 模块 | 负责什么 | 为什么需要 | 主要交互对象 |
| --- | --- | --- | --- |
| `frontend` | 展示赛程、比分、积分榜、淘汰赛和预测 | 为用户提供可视化界面 | FastAPI REST API |
| `api` | 接收前端请求并返回 JSON | 统一系统入口 | 前端、services、schemas |
| `data_sync` | 调用外部足球 API，并转换供应商数据 | 隔离不同第三方 API 的格式 | 外部 API、services |
| `services` | 编排同步、积分榜、对阵和预测业务 | 避免把业务逻辑写进接口文件 | repositories、predictor |
| `repositories` | 读写 PostgreSQL | 集中管理 SQLAlchemy 查询 | services、models |
| `models` | 定义数据库表结构 | 建立 Python 对象与数据表的映射 | repositories、database |
| `schemas` | 校验 API 输入和输出 | 保证接口数据格式清晰稳定 | api、services |
| `predictor` | 计算比分、概率和预测理由 | 让算法独立升级和测试 | services、数据库数据 |
| `database` | 保存真实比赛数据和预测结果 | 预测不能依赖前端输入或临时 API 响应 | data_sync、repositories |

## 核心数据流

```mermaid
flowchart LR
    A["外部足球 API"] --> B["data_sync 同步模块"]
    B --> C["PostgreSQL"]
    C --> D["Repositories 数据访问层"]
    D --> E["Services 业务服务层"]
    E --> F["Predictor 预测模块"]
    F --> C
    E --> G["FastAPI REST API"]
    G --> H["React 前端"]
```

预测结果也会保存到 PostgreSQL。前端只读取后端整理后的数据，不直接访问第三方足球 API。

## 一场比赛的请求流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant R as React
    participant A as FastAPI
    participant S as Service
    participant DB as PostgreSQL

    U->>R: 打开比赛详情页
    R->>A: GET /matches/{match_id}
    A->>S: 请求比赛详情
    S->>DB: 查询真实比赛和预测数据
    DB-->>S: 返回数据
    S-->>A: 组合详情与预测理由
    A-->>R: 返回 JSON
    R-->>U: 展示实时比分、概率和理由
```

## 设计原则

1. 外部 API 响应必须先写入 PostgreSQL。
2. 预测器只读取数据库中的已同步数据。
3. API 文件只处理 HTTP 请求，不编写复杂算法。
4. 第一版使用简单、可解释的预测公式。
5. 每个模块保持职责单一，但避免为了架构而过度拆分。


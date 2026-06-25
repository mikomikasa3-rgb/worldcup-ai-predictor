# 外部足球 API 与 data_sync 方案

## 文件作用

本文档说明 MVP 选择的数据供应商、同步流程、错误处理和未来替换方案。

## 为什么这样设计

真实比赛数据属于外部依赖。项目必须能处理密钥错误、网络失败、速率限制、
资源暂未开放和供应商字段变化，而不能让前端或预测算法直接承担这些问题。

## 与哪些文件交互

- 配置：`backend/app/data_sync/config.py`
- HTTP 客户端：`backend/app/data_sync/clients/football_data.py`
- JSON 映射：`backend/app/data_sync/mappers/football_data.py`
- 同步编排：`backend/app/data_sync/service.py`
- 本地积分榜：`backend/app/data_sync/standings_calculator.py`
- 数据表：`backend/app/models/`

## 默认供应商

MVP 默认使用 [football-data.org](https://www.football-data.org/) v4：

- 官方覆盖列表包含 FIFA World Cup。
- World Cup 的竞赛代码为 `WC`。
- 请求通过 `X-Auth-Token` Header 鉴权。
- 可以按竞赛和赛季读取球队与比赛。
- 免费注册适合大学作品集早期开发。

环境变量：

```env
FOOTBALL_DATA_API_TOKEN=your_token
FOOTBALL_DATA_BASE_URL=https://api.football-data.org/v4
FOOTBALL_DATA_COMPETITION_CODE=WC
FOOTBALL_DATA_SEASON=2026
```

不要把真实 Token 写入代码或提交到 GitHub。

## 为什么暂不把 API-Football 或 Sportmonks 作为默认值

二者可以作为后续商业级数据源，通常拥有更细的比赛事件和实时数据。MVP 首先
选择接口更简单、免费层容易开始的供应商，并通过 Client Protocol 和 DTO 保留
替换能力。

如果后续供应商确认能提供更低延迟的 2026 世界杯实时分钟、事件和阵容，只需：

1. 新增一个 Client。
2. 新增对应 Mapper。
3. 保持输出 `TeamData`、`MatchData`、`StandingData`。
4. DataSyncService 和预测算法无需重写。

## 同步流程

```mermaid
flowchart TD
    A["读取环境变量"] --> B["FootballDataClient"]
    B --> C["GET /competitions/WC/teams"]
    B --> D["GET /competitions/WC/matches"]
    B --> E["GET /competitions/WC/standings"]
    C --> F["Mapper 转换 DTO"]
    D --> F
    E --> F
    F --> G["DataSyncService Upsert"]
    G --> H["PostgreSQL"]
    G --> I["sync_logs"]
    E -->|404 或空数据| J["本地积分榜计算"]
    J --> H
```

完整同步必须按以下顺序：

1. 球队
2. 比赛
3. 积分榜

比赛需要引用球队外键，因此不能先同步比赛。

## Upsert 是什么

Upsert 表示：

- 数据库没有该外部 ID：新增记录。
- 数据库已有该外部 ID：更新比分、状态或球队资料。

这种方式允许定时重复同步，不会不断产生同一场比赛的副本。

## 比赛状态映射

| 外部状态 | 内部状态 |
| --- | --- |
| `SCHEDULED`, `TIMED` | `scheduled` |
| `IN_PLAY`, `PAUSED` | `live` |
| `FINISHED` | `finished` |
| `POSTPONED`, `SUSPENDED` | `postponed` |
| `CANCELLED` | `cancelled` |

## 阶段映射

| 外部阶段 | 内部阶段 |
| --- | --- |
| `GROUP_STAGE` | `group` |
| `LAST_32` | `round_of_32` |
| `LAST_16` | `round_of_16` |
| `QUARTER_FINALS` | `quarter_final` |
| `SEMI_FINALS` | `semi_final` |
| `FINAL` | `final` |

`THIRD_PLACE` 也会保存为 `third_place`，即使 MVP 页面暂时不重点展示。

## 积分榜回退方案

football-data.org 文档说明 `CUP` 类型赛事的 standings 资源可能返回 404。
因此同步服务：

1. 先请求官方 standings。
2. 如果有数据，直接保存。
3. 如果返回 404 或空数据，读取数据库中所有已结束小组赛。
4. 按胜 3 分、平 1 分、负 0 分计算。
5. 按积分、净胜球、进球数、球队名称排序。

本地排序是 MVP 简化规则，不等同于 FIFA 全部同分判定规则。真实赛事运行时，
仍优先采用官方积分榜；后续可加入相互战绩和公平竞赛积分。

## 错误处理

| 情况 | 系统行为 |
| --- | --- |
| 401/403 | 抛出鉴权错误 |
| 404 | 对积分榜启用本地计算 |
| 429 | 抛出速率限制错误 |
| 网络超时 | 抛出统一网络错误 |
| 同步失败 | 回滚业务数据并记录失败日志 |
| 同步成功 | 保存处理数量和完成时间 |

## 实时数据限制

“实时”表示供应商最新一次返回的数据，不代表毫秒级直播。刷新频率必须遵守账户
套餐限制。MVP 后续可以用定时任务每隔若干分钟同步；临近比赛时适当提高频率。

football-data.org 的比赛资源不保证提供实时比赛分钟，因此 `minute` 允许为空。
如果未来换用提供分钟字段的数据源，数据库和前端无需改表。

## 第三步与后续步骤边界

本步骤已经完成客户端、映射器、同步服务和单元测试。

以下内容留到第四步：

- PostgreSQL AsyncSession 配置
- FastAPI 依赖注入
- `POST /sync/matches`
- 定时任务
- 通用业务查询 API


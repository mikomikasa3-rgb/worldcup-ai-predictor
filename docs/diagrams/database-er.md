# World Cup Score Predictor：数据库 ER 设计

## 文件作用

本文档说明 MVP 数据库的表、字段、主外键关系和设计选择。

## 为什么这样设计

数据库是外部足球 API、后端业务服务和预测算法之间的稳定数据中心。所有真实
比赛数据先保存到数据库，预测结果也保存到数据库，前端不直接依赖第三方 API。

## 与哪些文件交互

- `backend/app/models/`：本文档对应的 SQLAlchemy 模型。
- `backend/app/data_sync/`：后续将外部数据写入这些表。
- `backend/app/repositories/`：后续负责查询和更新这些表。
- `backend/app/predictor/`：后续读取比赛和积分数据，并写入预测结果。

## ER 图

```mermaid
erDiagram
    TEAMS {
        int id PK
        string source_api
        string external_id
        string name
        string country_code
        string flag_url
        string group_name
        datetime created_at
        datetime updated_at
    }

    MATCHES {
        int id PK
        string source_api
        string external_id
        string stage
        string group_name
        int home_team_id FK
        int away_team_id FK
        int half_time_home_score
        int half_time_away_score
        int home_score
        int away_score
        string status
        datetime match_time
        int minute
        int winner_team_id FK
        datetime data_updated_at
        datetime created_at
    }

    STANDINGS {
        int id PK
        int team_id FK
        string group_name
        int played
        int wins
        int draws
        int losses
        int goals_for
        int goals_against
        int goal_difference
        int points
        int rank
        datetime updated_at
    }

    PREDICTIONS {
        int id PK
        int match_id FK
        int predicted_home_score
        int predicted_away_score
        decimal home_win_probability
        decimal away_win_probability
        decimal draw_probability
        int predicted_winner_id FK
        text reason
        jsonb reference_data
        string model_version
        string data_version
        datetime generated_at
    }

    SYNC_LOGS {
        int id PK
        string source_api
        string sync_type
        string status
        datetime started_at
        datetime finished_at
        int records_processed
        text message
    }

    TEAMS ||--o{ MATCHES : "主队"
    TEAMS ||--o{ MATCHES : "客队"
    TEAMS o|--o{ MATCHES : "真实胜者"
    TEAMS ||--o| STANDINGS : "拥有积分记录"
    MATCHES ||--o| PREDICTIONS : "拥有当前预测"
    TEAMS o|--o{ PREDICTIONS : "预测胜者"
```

`sync_logs` 是独立运行日志表，不需要外键。即使同步在写入任何球队或比赛之前
失败，也必须能够记录失败原因。

## 表关系

### teams → matches

一支球队可以参加多场比赛。`matches` 分别通过 `home_team_id`、
`away_team_id` 和 `winner_team_id` 引用球队。

淘汰赛的未来对阵可能暂时不知道参赛球队，所以主客队外键允许为空。确定晋级
球队后，data_sync 或 bracket service 再补充球队 ID。

### teams → standings

MVP 中每支球队只有一条当前积分记录，因此 `standings.team_id` 唯一。
`group_name + rank` 建立联合索引以便快速排序，但不设置唯一约束。这样两支球队
排名互换时，不会因为同步过程中的临时重复排名而使整个事务失败。

### matches → predictions

一场比赛最多保存一条“当前预测”。新数据到达时更新该记录，而不是创建重复
预测。V2 如需查看历史，可添加 `prediction_history` 表。

### teams → predictions

淘汰赛预测通过 `predicted_winner_id` 保存预计晋级球队。小组赛允许预测平局，
因此该字段可以为空。

## 重要字段说明

### source_api + external_id

不同足球 API 可能使用相同数字作为 ID，因此球队和比赛使用二者组成唯一约束。
以后更换供应商时不会误把两个来源的数据当成同一条记录。

### 半场与全场比分

`half_time_home_score` 和 `half_time_away_score` 用于展示上半场比分。
`home_score` 和 `away_score` 表示当前或全场比分，具体含义结合比赛状态判断。

### stage

使用字符串而不是数据库枚举，因为不同 API 的阶段名称可能不同。data_sync 会
统一映射为 `group`、`round_of_32`、`round_of_16`、`quarter_final`、
`semi_final` 或 `final`。

### reference_data

使用 PostgreSQL `JSONB` 保存一次预测的结构化依据，例如：

```json
{
  "home": {"played": 3, "goals_for": 6, "goals_against": 2, "win_rate": 0.67},
  "away": {"played": 3, "goals_for": 4, "goals_against": 3, "win_rate": 0.33}
}
```

前端可以展示这些参考数据，开发者也能复查预测理由是否与输入一致。

### data_version 和 model_version

- `data_version` 描述预测使用的数据快照。
- `model_version` 描述预测公式版本，例如 `simple-v1`。

二者共同回答：“这个结果使用什么算法和哪一批数据产生？”

## 删除规则

| 外键 | 删除规则 | 原因 |
| --- | --- | --- |
| 比赛 → 主队/客队 | `RESTRICT` | 有比赛记录时不允许误删球队 |
| 比赛 → 胜者 | `SET NULL` | 删除异常球队记录时保留比赛 |
| 积分榜 → 球队 | `CASCADE` | 球队删除后积分记录没有意义 |
| 预测 → 比赛 | `CASCADE` | 比赛删除后预测没有意义 |
| 预测 → 预测胜者 | `SET NULL` | 保留预测分数和理由 |

## 本步骤没有实现的内容

- 数据库连接和 Session
- Alembic 初始化与迁移脚本
- Repository 查询代码
- 外部 API 同步
- 预测公式
- FastAPI 接口

这些内容将在后续步骤按顺序实现。


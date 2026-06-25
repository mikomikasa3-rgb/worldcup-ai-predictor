# Contributing

感谢你愿意改进 World Cup Score Predictor。

## 开始前

1. 搜索现有 Issue，避免重复工作。
2. Bug 修复可以直接提交 PR。
3. 新功能或数据库结构变更建议先创建 Issue 讨论。
4. 不要提交 API Token、数据库密码、真实 `.env` 或用户数据。

## 本地开发

```powershell
git clone https://github.com/mikomikasa3-rgb/worldcup-ai-predictor.git
cd worldcup-ai-predictor
git switch -c feature/short-description
```

后端：

```powershell
python -m pip install -r backend\requirements.txt
$env:PYTHONPATH="backend"
python -m pytest backend\tests -q -p no:cacheprovider
```

前端：

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

## 分支命名

- `feature/...`：新功能
- `fix/...`：Bug 修复
- `docs/...`：文档
- `refactor/...`：重构
- `test/...`：测试
- `chore/...`：工具和依赖

## Commit 建议

使用简洁的 Conventional Commits：

```text
feat: add knockout prediction reason
fix: handle penalty shootout winner
docs: update Supabase deployment guide
test: cover live match status mapper
```

常用类型：`feat`、`fix`、`docs`、`test`、`refactor`、`chore`、`ci`。

## Pull Request

PR 应当：

- 一次解决一个清晰问题。
- 描述改动原因和验证方法。
- 新功能提供测试。
- UI 改动提供截图。
- 数据库变更说明迁移与回滚方法。
- 通过全部 CI。

## 代码风格

- Python 使用类型标注、短函数和中文关键注释。
- FastAPI Router 不直接写复杂 SQL。
- 外部 API 字段转换放在 Mapper。
- 预测公式只放在 `backend/app/predictor/`。
- React 页面不直接使用 Axios，统一通过 `services/`。
- 避免为了“架构感”引入不必要的抽象。

## 报告安全问题

请不要创建公开 Issue。按照 [SECURITY.md](SECURITY.md) 私下报告。

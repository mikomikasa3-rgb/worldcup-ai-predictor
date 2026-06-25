# GitHub 上传与开源协作指南

## 文件作用

指导项目第一次上传 GitHub，并建立适合大学作品集和开源协作的工作流。

## 一、首次上传

当前仓库已经初始化 Git，但尚未设置远程地址。

### 方式 A：GitHub CLI

```powershell
gh auth login
cd C:\Users\王亦轲\worldcup-predictor
git branch -M main
git add .
git commit -m "feat: complete world cup predictor MVP"
gh repo create worldcup-predictor --public --source=. --remote=origin --push
```

### 方式 B：GitHub 网站

1. 在 GitHub 创建空仓库 `worldcup-predictor`。
2. 不要额外创建 README、License 或 `.gitignore`。
3. 执行：

```powershell
git branch -M main
git add .
git commit -m "feat: complete world cup predictor MVP"
git remote add origin https://github.com/mikomikasa3-rgb/worldcup-ai-predictor.git
git push -u origin main
```

## 二、上传前检查

```powershell
git status
git diff --check
git ls-files | Select-String -Pattern "\.env$|node_modules|dist/"
```

确认 `.env`、`node_modules`、`dist`、`__pycache__` 未进入 Git。

## 三、分支策略

- `main`：随时可部署
- `feature/*`：新功能
- `fix/*`：Bug 修复
- `docs/*`：文档

```powershell
git switch main
git pull --ff-only
git switch -c feature/elo-rating
git add .
git commit -m "feat: add Elo rating prototype"
git push -u origin feature/elo-rating
```

然后创建 Pull Request。

## 四、保护 main

进入 `Settings → Branches → Add branch protection rule`：

- Branch name pattern：`main`
- Require a pull request before merging
- Require status checks to pass
- 选择 `Backend tests` 和 `Frontend checks`
- Require conversation resolution
- 禁止 force push 和删除分支

## 五、协作模板

仓库已提供 Bug、Feature、PR 模板，以及：

- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`

推荐标签：`good first issue`、`help wanted`、`bug`、`enhancement`、`documentation`、`frontend`、`backend`、`predictor`、`data-sync`。

## 六、CI 与 Dependabot

CI 在 Push 和 PR 时执行：

```text
Backend: 安装依赖 → pytest
Frontend: npm ci → ESLint → Vite build
```

Dependabot 每周检查 Python、npm 和 GitHub Actions 依赖。升级前先阅读变更并确认 CI。

## 七、定时同步 Secrets

进入 `Settings → Secrets and variables → Actions`，添加：

- `DEPLOYED_API_URL`
- `SYNC_API_KEY`

`sync-data.yml` 每 30 分钟同步比赛、积分榜和预测，也支持手动执行。非赛事期间可以禁用 Workflow。

## 八、Release

```powershell
git switch main
git pull --ff-only
git tag -a v0.1.0 -m "World Cup Score Predictor MVP"
git push origin v0.1.0
```

随后在 GitHub Releases 创建 `v0.1.0`，说明功能、部署地址、截图、测试结果和已知限制。

语义化版本：

- `0.1.1`：Bug 修复
- `0.2.0`：兼容的新功能
- `1.0.0`：稳定公开版本

## 九、作品集展示

仓库首页建议补充 Vercel 地址、Swagger 地址、截图、架构图、ER 图和 CI 徽章。

GitHub About：

```text
Description: 2026 World Cup live scores and explainable score predictions
Topics: react, fastapi, postgresql, world-cup, data-engineering, prediction
Website: Vercel 部署地址
```

## 十、开源注意事项

- football-data.org 数据受其服务条款约束；MIT License 只覆盖本项目代码。
- FIFA 名称和赛事标识可能涉及商标，不要暗示本项目是官方产品。
- 不要把预测宣传成保证收益或投注建议。
- 合并贡献前确认代码来源和 License 兼容性。

## 协作流程

```mermaid
flowchart LR
    Issue["Issue"] --> Branch["Feature Branch"]
    Branch --> PR["Pull Request"]
    PR --> CI["Backend + Frontend CI"]
    CI --> Review["Review"]
    Review --> Main["Merge to main"]
    Main --> Deploy["Vercel / Render Deploy"]
    Main --> Release["Tag and Release"]
```

## 推荐学习顺序

1. Git add、commit、push。
2. Branch 与 Pull Request。
3. CI 状态检查。
4. Issue 与代码评审。
5. GitHub Secrets 和定时 Workflow。
6. Semantic Versioning 与 Release。
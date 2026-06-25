# Security Policy

## 支持范围

安全修复优先针对默认分支和最近发布版本。

## 私下报告

请使用 GitHub Security Advisory 的 **Report a vulnerability** 功能，不要公开创建 Issue。

报告请包含：

- 受影响路径或版本
- 重现步骤
- 潜在影响
- 建议修复方式

## 敏感信息

以下内容不得提交：

- `FOOTBALL_DATA_API_TOKEN`
- `DATABASE_URL`
- `SYNC_API_KEY`
- Supabase、Render、Vercel 或 GitHub Token
- 真实 `.env`

如果密钥被提交：

1. 立即在供应商控制台撤销并重新生成。
2. 更新部署环境变量。
3. 清理 Git 历史中的秘密。
4. 检查访问日志和异常同步记录。

## 同步端点

生产环境必须设置 `SYNC_API_KEY`。三个 `/sync/*` 端点会写数据库并消耗外部 API 配额。

# 作用：构建 React 静态资源并由 Nginx 提供服务。
# 设计：多阶段构建，最终镜像不包含 Node.js 和源代码依赖。
# 交互：frontend/package-lock.json、Vite、nginx.conf。
FROM node:22-alpine AS builder

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend ./

ARG VITE_API_BASE_URL=/api
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}

RUN npm run build

FROM nginx:1.27-alpine

COPY docker/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

/**
 * 作用：创建全站共享的 Axios 实例。
 * 原因：部署时只需修改 VITE_API_BASE_URL，不必逐个修改请求文件。
 * 交互：matchApi、standingsApi、predictionApi。
 */
import axios from "axios";

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api",
  timeout: 12_000,
});


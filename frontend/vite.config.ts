/**
 * 作用：配置 React、TailwindCSS 和本地开发代理。
 * 原因：前端统一请求 /api，开发时由 Vite 转发到 FastAPI。
 * 交互：src/services/http.ts、FastAPI localhost:8000。
 */
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});

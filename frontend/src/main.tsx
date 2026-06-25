/**
 * 作用：挂载 React 应用和 Router。
 * 原因：入口文件只负责初始化，不包含页面业务。
 * 交互：router/index.tsx、styles.css。
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router-dom";
import { router } from "./router";
import "./styles.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
);


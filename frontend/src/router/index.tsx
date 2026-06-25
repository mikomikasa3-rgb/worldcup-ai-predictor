/**
 * 作用：定义七个页面与比赛详情路由。
 * 原因：页面路径集中管理，布局只声明一次。
 * 交互：AppLayout 和 pages。
 */
import { createBrowserRouter } from "react-router-dom";
import { AppLayout } from "../components/layout/AppLayout";
import { HomePage } from "../pages/HomePage";
import { KnockoutPage } from "../pages/KnockoutPage";
import { LiveScorePage } from "../pages/LiveScorePage";
import { MatchDetailPage } from "../pages/MatchDetailPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import { PredictionsPage } from "../pages/PredictionsPage";
import { SchedulePage } from "../pages/SchedulePage";
import { StandingsPage } from "../pages/StandingsPage";

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      { path: "/", element: <HomePage /> },
      { path: "/schedule", element: <SchedulePage /> },
      { path: "/live", element: <LiveScorePage /> },
      { path: "/standings", element: <StandingsPage /> },
      { path: "/knockout", element: <KnockoutPage /> },
      { path: "/predictions", element: <PredictionsPage /> },
      { path: "/matches/:matchId", element: <MatchDetailPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);


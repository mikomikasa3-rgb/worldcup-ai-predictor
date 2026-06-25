/**
 * 作用：提供导航栏、移动端导航和页脚。
 * 原因：所有页面共享稳定入口和品牌信息。
 * 交互：router、各页面。
 */
import { NavLink, Outlet } from "react-router-dom";

const links = [
  ["/", "首页"],
  ["/schedule", "赛程"],
  ["/live", "实时"],
  ["/standings", "积分榜"],
  ["/knockout", "淘汰赛"],
  ["/predictions", "AI 预测"],
];

export function AppLayout() {
  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-50 border-b border-white/8 bg-[#07111f]/88 backdrop-blur-xl">
        <div className="shell flex h-18 items-center justify-between gap-6">
          <NavLink to="/" className="flex items-center gap-3">
            <span className="logo-mark">26</span>
            <span>
              <strong className="block text-sm tracking-[0.12em] text-white">WORLD CUP</strong>
              <span className="block text-[10px] tracking-[0.25em] text-cyan-300">SCORE PREDICTOR</span>
            </span>
          </NavLink>
          <nav className="hidden items-center gap-1 lg:flex">
            {links.map(([to, label]) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `nav-link ${isActive ? "nav-link-active" : ""}`
                }
              >
                {label}
              </NavLink>
            ))}
          </nav>
          <div className="live-pill">
            <span className="live-dot" />
            数据同步
          </div>
        </div>
        <nav className="shell flex gap-1 overflow-x-auto pb-3 lg:hidden">
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `nav-link whitespace-nowrap ${isActive ? "nav-link-active" : ""}`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className="shell py-8 md:py-12">
        <Outlet />
      </main>
      <footer className="mt-16 border-t border-white/8">
        <div className="shell flex flex-col gap-3 py-8 text-xs text-slate-500 md:flex-row md:justify-between">
          <span>World Cup Score Predictor · University Portfolio Project</span>
          <span>真实数据驱动 · Simple V1 可解释算法</span>
        </div>
      </footer>
    </div>
  );
}


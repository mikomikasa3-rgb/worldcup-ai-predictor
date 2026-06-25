/** 作用：处理未知路由。交互：React Router。 */
import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="state-card py-20 text-center">
      <p className="score-number text-6xl text-white">404</p>
      <h1 className="mt-4 text-xl font-bold text-white">这一页没有进入淘汰赛</h1>
      <Link to="/" className="button-primary mt-6 inline-block">返回首页</Link>
    </div>
  );
}

/** 作用：展示首页赛事概览数字。交互：HomePage。 */
export function StatCard({
  value,
  label,
  detail,
}: {
  value: string | number;
  label: string;
  detail: string;
}) {
  return (
    <div className="panel p-5">
      <p className="score-number text-3xl text-white">{value}</p>
      <p className="mt-2 text-sm font-bold text-slate-200">{label}</p>
      <p className="mt-1 text-xs text-slate-500">{detail}</p>
    </div>
  );
}

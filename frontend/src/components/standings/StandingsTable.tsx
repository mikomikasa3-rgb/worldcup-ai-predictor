/**
 * 作用：展示一个小组的完整积分榜。
 * 原因：桌面端保持表格对齐，移动端允许横向滚动。
 * 交互：StandingsPage。
 */
import type { Standing } from "../../types/api";

export function StandingsTable({
  group,
  rows,
}: {
  group: string;
  rows: Standing[];
}) {
  return (
    <section className="panel overflow-hidden">
      <header className="flex items-center justify-between border-b border-white/8 px-5 py-4">
        <div>
          <p className="eyebrow">GROUP</p>
          <h2 className="text-xl font-black text-white">{group} 组</h2>
        </div>
        <span className="tag">4 支球队</span>
      </header>
      <div className="overflow-x-auto">
        <table className="w-full min-w-155 text-left text-xs">
          <thead className="bg-white/[0.025] text-[10px] uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-4 py-3">#</th>
              <th className="px-4 py-3">球队</th>
              <th className="px-3 py-3">场</th>
              <th className="px-3 py-3">胜</th>
              <th className="px-3 py-3">平</th>
              <th className="px-3 py-3">负</th>
              <th className="px-3 py-3">进/失</th>
              <th className="px-3 py-3">净胜</th>
              <th className="px-4 py-3 text-right">积分</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/6">
            {rows.map((row) => (
              <tr key={row.id} className="transition hover:bg-white/[0.025]">
                <td className="px-4 py-4">
                  <span className={row.rank <= 2 ? "rank-qualified" : "rank-normal"}>{row.rank}</span>
                </td>
                <td className="px-4 py-4">
                  <div className="flex items-center gap-2.5 font-semibold text-white">
                    {row.team.flag_url ? (
                      <img src={row.team.flag_url} alt="" className="h-6 w-6 rounded-full object-cover" />
                    ) : (
                      <span className="h-6 w-6 rounded-full bg-white/8" />
                    )}
                    {row.team.name}
                  </div>
                </td>
                <td className="px-3 py-4">{row.played}</td>
                <td className="px-3 py-4">{row.wins}</td>
                <td className="px-3 py-4">{row.draws}</td>
                <td className="px-3 py-4">{row.losses}</td>
                <td className="px-3 py-4">{row.goals_for}/{row.goals_against}</td>
                <td className="px-3 py-4">{row.goal_difference > 0 ? "+" : ""}{row.goal_difference}</td>
                <td className="px-4 py-4 text-right text-base font-black text-cyan-300">{row.points}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}


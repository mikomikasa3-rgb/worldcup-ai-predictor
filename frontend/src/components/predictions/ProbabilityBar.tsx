/**
 * 作用：用水平条直观比较主胜、平局和客胜概率。
 * 原因：概率关系比三个孤立数字更容易理解。
 * 交互：PredictionCard、MatchDetailPage。
 */
import { toPercent } from "../../utils/format";

interface Props {
  home: string | number;
  draw: string | number | null;
  away: string | number;
}

export function ProbabilityBar({ home, draw, away }: Props) {
  const h = Number(home);
  const d = Number(draw ?? 0);
  const a = Number(away);
  return (
    <div>
      <div className="mb-2 flex justify-between text-[11px] font-semibold">
        <span className="text-cyan-300">主队 {toPercent(home)}</span>
        {draw !== null && <span className="text-slate-400">平局 {toPercent(draw)}</span>}
        <span className="text-violet-300">客队 {toPercent(away)}</span>
      </div>
      <div className="flex h-2 overflow-hidden rounded-full bg-white/8">
        <span className="bg-cyan-300" style={{ width: `${h * 100}%` }} />
        {draw !== null && <span className="bg-slate-500" style={{ width: `${d * 100}%` }} />}
        <span className="bg-violet-400" style={{ width: `${a * 100}%` }} />
      </div>
    </div>
  );
}


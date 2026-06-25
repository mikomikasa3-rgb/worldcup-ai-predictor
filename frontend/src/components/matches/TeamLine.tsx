/** 作用：显示国旗、球队名和可选比分。交互：MatchCard、Bracket。 */
import type { Team } from "../../types/api";

interface Props {
  team: Team | null;
  score?: number | null;
  emphasized?: boolean;
}

export function TeamLine({ team, score, emphasized }: Props) {
  return (
    <div className={`flex items-center gap-3 ${emphasized ? "text-white" : "text-slate-300"}`}>
      {team?.flag_url ? (
        <img src={team.flag_url} alt="" className="h-7 w-7 rounded-full object-cover ring-1 ring-white/15" />
      ) : (
        <span className="grid h-7 w-7 place-items-center rounded-full bg-white/8 text-[9px] text-slate-400">
          {team?.country_code ?? "TBD"}
        </span>
      )}
      <span className="min-w-0 flex-1 truncate text-sm font-semibold">{team?.name ?? "待定"}</span>
      {score !== undefined && (
        <strong className="score-number text-2xl">{score ?? "–"}</strong>
      )}
    </div>
  );
}


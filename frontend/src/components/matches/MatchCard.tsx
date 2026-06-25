/**
 * 作用：同时展示真实比分、预测比分、状态和详情入口。
 * 原因：这是网站最核心、复用最多的信息单元。
 * 交互：Schedule、Live、Home、MatchDetail。
 */
import { Link } from "react-router-dom";
import type { Match, Prediction } from "../../types/api";
import { formatDateTime, formatStage, statusLabel, toPercent } from "../../utils/format";
import { TeamLine } from "./TeamLine";

interface Props {
  match: Match;
  prediction?: Prediction | null;
}

export function MatchCard({ match, prediction = match.prediction }: Props) {
  const isLive = match.status === "live";
  return (
    <article className="panel group overflow-hidden">
      <div className="flex items-center justify-between border-b border-white/7 px-5 py-3">
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span>{formatStage(match.stage)}</span>
          {match.group_name && <span className="tag">组 {match.group_name}</span>}
        </div>
        <span className={isLive ? "status-live" : "status-chip"}>
          {isLive && <span className="live-dot" />}
          {isLive && match.minute ? `${match.minute}' · ` : ""}
          {statusLabel[match.status]}
        </span>
      </div>
      <div className="grid gap-5 p-5 md:grid-cols-[1fr_auto]">
        <div className="space-y-3">
          <TeamLine team={match.home_team} score={match.home_score} emphasized />
          <TeamLine team={match.away_team} score={match.away_score} emphasized />
          <p className="pt-1 text-xs text-slate-500">{formatDateTime(match.match_time)}</p>
        </div>
        <div className="min-w-35 rounded-xl bg-cyan-300/[0.06] p-3 text-center ring-1 ring-cyan-300/15">
          <p className="text-[10px] uppercase tracking-[0.2em] text-cyan-300">系统预测</p>
          <p className="score-number mt-2 text-3xl text-white">
            {prediction
              ? `${prediction.predicted_home_score} : ${prediction.predicted_away_score}`
              : "– : –"}
          </p>
          <p className="mt-2 text-[10px] text-slate-500">
            {prediction ? `主胜 ${toPercent(prediction.home_win_probability)}` : "等待模型更新"}
          </p>
        </div>
      </div>
      <Link
        to={`/matches/${match.id}`}
        className="block border-t border-white/7 px-5 py-3 text-right text-xs font-semibold text-cyan-300 transition group-hover:bg-white/[0.025]"
      >
        查看比赛详情 →
      </Link>
    </article>
  );
}


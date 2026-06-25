/**
 * 作用：重点展示真实比分、预测、胜率条、理由和参考数据。
 * 原因：这是用户理解算法可解释性的核心页面。
 * 交互：GET /matches/{id}、ProbabilityBar。
 */
import { useCallback } from "react";
import { Link, useParams } from "react-router-dom";
import { AsyncState } from "../components/common/AsyncState";
import { ProbabilityBar } from "../components/predictions/ProbabilityBar";
import { useApi } from "../hooks/useApi";
import { getMatch } from "../services/matchApi";
import type { Match } from "../types/api";
import { formatDateTime, formatStage, statusLabel } from "../utils/format";

export function MatchDetailPage() {
  const { matchId } = useParams();
  const load = useCallback(() => getMatch(Number(matchId)), [matchId]);
  const { data: match, loading, error } = useApi<Match | null>(load, null);
  const prediction = match?.prediction;
  const reference = prediction?.reference_data as
    | { home?: Record<string, number | string>; away?: Record<string, number | string> }
    | undefined;

  return (
    <AsyncState loading={loading} error={error} empty={!match} emptyText="找不到这场比赛。">
      {match && (
        <>
          <Link to="/schedule" className="text-xs font-semibold text-cyan-300">← 返回赛程</Link>
          <section className="mt-5 overflow-hidden rounded-[2rem] border border-white/10 bg-white/[0.035]">
            <header className="flex flex-wrap items-center justify-between gap-3 border-b border-white/8 px-6 py-4">
              <div className="flex gap-2 text-xs text-slate-400">
                <span>{formatStage(match.stage)}</span>
                {match.group_name && <span className="tag">组 {match.group_name}</span>}
              </div>
              <span className={match.status === "live" ? "status-live" : "status-chip"}>
                {statusLabel[match.status]}
              </span>
            </header>
            <div className="grid items-center gap-8 px-6 py-10 md:grid-cols-[1fr_auto_1fr] md:px-12">
              <div className="md:text-right"><TeamHero team={match.home_team} /></div>
              <div className="text-center">
                <p className="text-xs text-slate-500">{formatDateTime(match.match_time)}</p>
                <p className="score-number my-3 text-6xl text-white">
                  {match.home_score ?? "–"}<span className="mx-3 text-slate-600">:</span>{match.away_score ?? "–"}
                </p>
                <p className="text-xs text-slate-500">
                  半场 {match.half_time_home_score ?? "–"} : {match.half_time_away_score ?? "–"}
                </p>
              </div>
              <TeamHero team={match.away_team} />
            </div>
          </section>

          <div className="mt-6 grid gap-6 lg:grid-cols-[.8fr_1.2fr]">
            <section className="panel p-6">
              <p className="eyebrow">PREDICTED SCORE</p>
              <p className="score-number mt-3 text-5xl text-white">
                {prediction ? `${prediction.predicted_home_score} : ${prediction.predicted_away_score}` : "– : –"}
              </p>
              <p className="mt-3 text-sm text-slate-400">
                {prediction?.predicted_winner
                  ? `预测晋级：${prediction.predicted_winner.name}`
                  : "小组赛允许预测平局"}
              </p>
              {prediction && (
                <div className="mt-7">
                  <ProbabilityBar
                    home={prediction.home_win_probability}
                    draw={prediction.draw_probability}
                    away={prediction.away_win_probability}
                  />
                </div>
              )}
            </section>
            <section className="panel p-6">
              <p className="eyebrow">WHY THIS SCORE</p>
              <h2 className="mt-2 text-xl font-black text-white">预测理由</h2>
              <p className="mt-4 text-sm leading-7 text-slate-300">
                {prediction?.reason ?? "预测尚未生成。同步真实比赛后，系统会在这里解释比分依据。"}
              </p>
              {prediction && (
                <div className="mt-5 flex flex-wrap gap-2 text-[10px] text-slate-500">
                  <span className="tag">{prediction.model_version}</span>
                  <span className="tag">数据版本 {prediction.data_version.slice(0, 10)}</span>
                </div>
              )}
            </section>
          </div>

          {reference && (
            <section className="mt-6 panel p-6">
              <p className="eyebrow">REFERENCE DATA</p>
              <h2 className="mt-2 text-xl font-black text-white">模型参考数据</h2>
              <div className="mt-5 grid gap-4 md:grid-cols-2">
                <ReferenceTable title={match.home_team?.name ?? "主队"} data={reference.home} />
                <ReferenceTable title={match.away_team?.name ?? "客队"} data={reference.away} />
              </div>
            </section>
          )}
        </>
      )}
    </AsyncState>
  );
}

function TeamHero({ team }: { team: Match["home_team"] }) {
  return (
    <div>
      {team?.flag_url ? (
        <img src={team.flag_url} alt="" className="mx-auto h-20 w-20 rounded-full object-cover ring-4 ring-white/8 md:mx-0 md:inline-block" />
      ) : (
        <span className="mx-auto grid h-20 w-20 place-items-center rounded-full bg-white/8 text-slate-500 md:mx-0">{team?.country_code ?? "TBD"}</span>
      )}
      <h1 className="mt-4 text-2xl font-black text-white">{team?.name ?? "待定球队"}</h1>
      <p className="mt-1 text-xs tracking-wider text-slate-500">{team?.country_code}</p>
    </div>
  );
}

function ReferenceTable({ title, data }: { title: string; data?: Record<string, number | string> }) {
  const labels: Record<string, string> = {
    played: "比赛场次", win_rate: "胜率", goals_for_per_game: "场均进球",
    goals_against_per_game: "场均失球", goal_difference_per_game: "场均净胜球",
    points_per_game: "场均积分", knockout_wins: "淘汰赛胜场", path_strength: "路径强度", rating: "综合评分",
  };
  return (
    <div className="rounded-xl bg-white/[0.025] p-4 ring-1 ring-white/7">
      <h3 className="mb-3 font-bold text-white">{title}</h3>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-2 text-xs">
        {Object.entries(data ?? {}).filter(([key]) => labels[key]).map(([key, value]) => (
          <div key={key} className="contents">
            <dt className="text-slate-500">{labels[key]}</dt>
            <dd className="text-right font-semibold text-slate-200">{String(value)}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}


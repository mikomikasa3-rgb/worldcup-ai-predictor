/**
 * 作用：横向展示五轮淘汰赛对阵。
 * 原因：保留树状图阅读顺序，同时适配手机横向滚动。
 * 交互：KnockoutPage、MatchCard 数据。
 */
import { Link } from "react-router-dom";
import type { KnockoutStage } from "../../types/api";
import { TeamLine } from "../matches/TeamLine";

export function KnockoutBracket({ stages }: { stages: KnockoutStage[] }) {
  return (
    <div className="overflow-x-auto pb-4">
      <div className="grid min-w-350 grid-cols-5 gap-5">
        {stages.map((stage) => (
          <section key={stage.stage}>
            <header className="mb-4 border-t-2 border-cyan-300 pt-3">
              <p className="eyebrow">KNOCKOUT</p>
              <h2 className="text-base font-black text-white">{stage.display_name}</h2>
              <p className="mt-1 text-xs text-slate-500">{stage.matches.length} 场比赛</p>
            </header>
            <div className="space-y-4">
              {stage.matches.length ? (
                stage.matches.map(({ match, prediction }) => (
                  <Link
                    to={`/matches/${match.id}`}
                    key={match.id}
                    className="panel block p-4 transition hover:-translate-y-0.5 hover:border-cyan-300/30"
                  >
                    <div className="space-y-2">
                      <TeamLine team={match.home_team} score={match.home_score} />
                      <TeamLine team={match.away_team} score={match.away_score} />
                    </div>
                    <div className="mt-3 flex justify-between border-t border-white/7 pt-3 text-[10px]">
                      <span className="text-slate-500">预测</span>
                      <span className="font-bold text-cyan-300">
                        {prediction
                          ? `${prediction.predicted_home_score}:${prediction.predicted_away_score}`
                          : "等待数据"}
                      </span>
                    </div>
                  </Link>
                ))
              ) : (
                <div className="bracket-placeholder">晋级球队待定</div>
              )}
            </div>
          </section>
        ))}
      </div>
    </div>
  );
}


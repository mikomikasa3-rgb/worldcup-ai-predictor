/** 作用：展示预测比分、概率、晋级球队和理由。交互：PredictionsPage。 */
import { Link } from "react-router-dom";
import type { Prediction } from "../../types/api";
import { formatDateTime } from "../../utils/format";
import { ProbabilityBar } from "./ProbabilityBar";

export function PredictionCard({ prediction }: { prediction: Prediction }) {
  return (
    <article className="panel p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="eyebrow">MATCH #{prediction.match_id}</p>
          <h3 className="mt-1 text-lg font-bold text-white">
            预测比分 {prediction.predicted_home_score} : {prediction.predicted_away_score}
          </h3>
        </div>
        <span className="tag">{prediction.model_version}</span>
      </div>
      <div className="my-5">
        <ProbabilityBar
          home={prediction.home_win_probability}
          draw={prediction.draw_probability}
          away={prediction.away_win_probability}
        />
      </div>
      {prediction.predicted_winner && (
        <p className="mb-3 text-sm text-emerald-300">
          预测晋级：{prediction.predicted_winner.name}
        </p>
      )}
      <p className="line-clamp-3 text-sm leading-6 text-slate-400">{prediction.reason}</p>
      <div className="mt-5 flex items-center justify-between border-t border-white/7 pt-4 text-xs">
        <span className="text-slate-500">{formatDateTime(prediction.generated_at)}</span>
        <Link to={`/matches/${prediction.match_id}`} className="font-semibold text-cyan-300">
          查看依据 →
        </Link>
      </div>
    </article>
  );
}

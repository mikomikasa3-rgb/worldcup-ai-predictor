/** 作用：展示系统当前生成的全部比赛预测。交互：getPredictions、PredictionCard。 */
import { AsyncState } from "../components/common/AsyncState";
import { PageHeader } from "../components/common/PageHeader";
import { PredictionCard } from "../components/predictions/PredictionCard";
import { useApi } from "../hooks/useApi";
import { getPredictions } from "../services/predictionApi";

export function PredictionsPage() {
  const { data, loading, error } = useApi(getPredictions, []);
  return (
    <>
      <PageHeader
        eyebrow="EXPLAINABLE FORECASTS"
        title="系统自动预测"
        description="模型根据本届世界杯已完成比赛持续重算。概率是统计倾向，不是结果保证。"
        action={<span className="tag">Simple V1 · 可解释</span>}
      />
      <AsyncState
        loading={loading}
        error={error}
        empty={!data.length}
        emptyText="尚未生成预测。请先同步比赛，再调用 POST /sync/predictions。"
      >
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {data.map((prediction) => <PredictionCard key={prediction.id} prediction={prediction} />)}
        </div>
      </AsyncState>
    </>
  );
}


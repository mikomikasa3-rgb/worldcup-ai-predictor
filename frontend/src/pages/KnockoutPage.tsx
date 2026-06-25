/** 作用：展示五轮淘汰赛、真实比分与预测比分。交互：getKnockout、KnockoutBracket。 */
import { AsyncState } from "../components/common/AsyncState";
import { PageHeader } from "../components/common/PageHeader";
import { KnockoutBracket } from "../components/knockout/KnockoutBracket";
import { useApi } from "../hooks/useApi";
import { getKnockout } from "../services/matchApi";

export function KnockoutPage() {
  const { data, loading, error } = useApi(getKnockout, []);
  return (
    <>
      <PageHeader
        eyebrow="ROAD TO THE FINAL"
        title="淘汰赛对阵"
        description="真实晋级球队会自动进入下一轮；每张对阵卡同时显示真实比分与系统预测。"
        action={<span className="tag">横向滚动查看完整路径</span>}
      />
      <AsyncState loading={loading} error={error} empty={!data.length} emptyText="淘汰赛结构正在生成。">
        <KnockoutBracket stages={data} />
      </AsyncState>
    </>
  );
}


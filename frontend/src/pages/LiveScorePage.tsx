/** 作用：集中展示进行中比赛及上下半场比分。交互：getLiveMatches。 */
import { AsyncState } from "../components/common/AsyncState";
import { PageHeader } from "../components/common/PageHeader";
import { MatchCard } from "../components/matches/MatchCard";
import { useApi } from "../hooks/useApi";
import { getLiveMatches } from "../services/matchApi";

export function LiveScorePage() {
  const { data, loading, error } = useApi(getLiveMatches, []);
  return (
    <>
      <PageHeader
        eyebrow="LIVE CENTRE"
        title="实时比分"
        description="显示供应商最近一次同步的比赛分钟、半场比分、当前比分和比赛状态。"
        action={<span className="live-pill"><span className="live-dot" /> 自动更新预留</span>}
      />
      <AsyncState
        loading={loading}
        error={error}
        empty={!data.length}
        emptyText="现在没有正在进行的比赛。比赛开始后，实时比分会出现在这里。"
      >
        <div className="grid gap-4 lg:grid-cols-2">{data.map((match) => <MatchCard key={match.id} match={match} />)}</div>
      </AsyncState>
    </>
  );
}

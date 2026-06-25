/** 作用：展示全部小组赛与淘汰赛赛程。交互：getMatches、MatchCard。 */
import { useState } from "react";
import { AsyncState } from "../components/common/AsyncState";
import { PageHeader } from "../components/common/PageHeader";
import { MatchCard } from "../components/matches/MatchCard";
import { useApi } from "../hooks/useApi";
import { getMatches } from "../services/matchApi";

const filters = [
  ["all", "全部"],
  ["group", "小组赛"],
  ["round_of_32", "32 强"],
  ["round_of_16", "16 强"],
  ["quarter_final", "八强"],
  ["semi_final", "半决赛"],
  ["final", "决赛"],
];

export function SchedulePage() {
  const { data, loading, error } = useApi(getMatches, []);
  const [filter, setFilter] = useState("all");
  const matches = filter === "all" ? data : data.filter((match) => match.stage === filter);
  return (
    <>
      <PageHeader
        eyebrow="TOURNAMENT SCHEDULE"
        title="完整赛程"
        description="从十二组小组赛到纽约新泽西决赛，比赛状态与比分由外部数据源持续同步。"
      />
      <div className="mb-6 flex gap-2 overflow-x-auto pb-2">
        {filters.map(([value, label]) => (
          <button
            key={value}
            onClick={() => setFilter(value)}
            className={`filter-button ${filter === value ? "filter-button-active" : ""}`}
          >
            {label}
          </button>
        ))}
      </div>
      <AsyncState loading={loading} error={error} empty={!matches.length} emptyText="当前阶段暂无赛程数据。">
        <div className="grid gap-4 lg:grid-cols-2">
          {matches.map((match) => <MatchCard key={match.id} match={match} />)}
        </div>
      </AsyncState>
    </>
  );
}


/** 作用：按十二个小组展示自动排序积分榜。交互：getStandings、StandingsTable。 */
import { AsyncState } from "../components/common/AsyncState";
import { PageHeader } from "../components/common/PageHeader";
import { StandingsTable } from "../components/standings/StandingsTable";
import { useApi } from "../hooks/useApi";
import { getStandings } from "../services/standingsApi";

export function StandingsPage() {
  const { data, loading, error } = useApi(getStandings, []);
  const groups = data.reduce<Record<string, typeof data>>((result, row) => {
    (result[row.group_name] ??= []).push(row);
    return result;
  }, {});
  return (
    <>
      <PageHeader
        eyebrow="GROUP TABLES"
        title="十二组积分榜"
        description="按积分、净胜球和进球数展示球队排名。亮色排名表示当前晋级区域。"
        action={<span className="tag">A — L 组</span>}
      />
      <AsyncState loading={loading} error={error} empty={!data.length} emptyText="积分榜将在比赛数据同步后生成。">
        <div className="grid gap-5 xl:grid-cols-2">
          {Object.entries(groups)
            .sort(([a], [b]) => a.localeCompare(b))
            .map(([group, rows]) => (
              <StandingsTable key={group} group={group} rows={rows ?? []} />
            ))}
        </div>
      </AsyncState>
    </>
  );
}


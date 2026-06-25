/**
 * 作用：首页汇总今日比赛、实时比分、热门预测和赛事概览。
 * 原因：让用户在一个页面快速掌握世界杯当前状态。
 * 交互：matches、teams、predictions API 与 MatchCard。
 */
import { useCallback } from "react";
import { Link } from "react-router-dom";
import { AsyncState } from "../components/common/AsyncState";
import { StatCard } from "../components/common/StatCard";
import { MatchCard } from "../components/matches/MatchCard";
import { useApi } from "../hooks/useApi";
import { getMatches, getTeams } from "../services/matchApi";
import { getPredictions } from "../services/predictionApi";

export function HomePage() {
  const load = useCallback(async () => {
    const [matches, teams, predictions] = await Promise.all([
      getMatches(),
      getTeams(),
      getPredictions(),
    ]);
    return { matches, teams, predictions };
  }, []);
  const { data, loading, error } = useApi(load, {
    matches: [],
    teams: [],
    predictions: [],
  });
  const live = data.matches.filter((match) => match.status === "live");
  const upcoming = data.matches
    .filter((match) => match.status === "scheduled")
    .slice(0, 3);
  const shown = live.length ? live : upcoming;

  return (
    <>
      <section className="hero-grid relative overflow-hidden rounded-[2rem] border border-white/10 px-6 py-12 md:px-12 md:py-16">
        <div className="relative z-10 max-w-3xl">
          <p className="eyebrow">FIFA WORLD CUP 2026 · DATA LAB</p>
          <h1 className="mt-4 text-4xl font-black leading-[0.95] tracking-tight text-white md:text-7xl">
            每一场比赛，
            <span className="block text-gradient">都有数据的答案。</span>
          </h1>
          <p className="mt-6 max-w-xl text-sm leading-7 text-slate-300 md:text-base">
            实时比分、十二组积分榜与逐场更新的可解释预测。
            模型只读取已经发生的真实比赛，让每个比分都有依据。
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/live" className="button-primary">查看实时比分</Link>
            <Link to="/predictions" className="button-secondary">探索 AI 预测</Link>
          </div>
        </div>
        <div className="orb orb-one" />
        <div className="orb orb-two" />
        <div className="hero-score">3:1</div>
      </section>

      <section className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard value={data.teams.length || 48} label="参赛球队" detail="跨越三大主办国" />
        <StatCard value="12" label="小组" detail="每组四支球队" />
        <StatCard value={data.matches.length || "104"} label="比赛总数" detail="从小组赛到决赛" />
        <StatCard value={data.predictions.length} label="当前预测" detail="随真实结果持续更新" />
      </section>

      <section className="mt-12">
        <div className="mb-5 flex items-end justify-between">
          <div>
            <p className="eyebrow">{live.length ? "LIVE NOW" : "UP NEXT"}</p>
            <h2 className="section-title">{live.length ? "正在进行" : "即将开赛"}</h2>
          </div>
          <Link to="/schedule" className="text-xs font-semibold text-cyan-300">全部赛程 →</Link>
        </div>
        <AsyncState
          loading={loading}
          error={error}
          empty={!shown.length}
          emptyText="比赛数据同步后，这里会展示最近赛程。"
        >
          <div className="grid gap-4 lg:grid-cols-3">
            {shown.map((match) => <MatchCard key={match.id} match={match} />)}
          </div>
        </AsyncState>
      </section>

      <section className="mt-12 grid gap-5 lg:grid-cols-[1.25fr_.75fr]">
        <div className="panel p-6 md:p-8">
          <p className="eyebrow">HOW IT WORKS</p>
          <h2 className="section-title">不是猜，是持续更新的计算</h2>
          <div className="mt-7 grid gap-5 md:grid-cols-3">
            {[
              ["01", "同步真实数据", "从足球 API 获取赛程、比分与积分。"],
              ["02", "重建球队表现", "计算攻防、胜率、净胜球与晋级路径。"],
              ["03", "生成可解释预测", "输出比分、概率、晋级球队与中文理由。"],
            ].map(([number, title, text]) => (
              <div key={number}>
                <span className="step-number">{number}</span>
                <h3 className="mt-3 font-bold text-white">{title}</h3>
                <p className="mt-2 text-xs leading-5 text-slate-500">{text}</p>
              </div>
            ))}
          </div>
        </div>
        <div className="panel-accent p-6 md:p-8">
          <p className="eyebrow text-[#07111f]/60">MODEL STATUS</p>
          <h2 className="mt-2 text-2xl font-black text-[#07111f]">Simple V1</h2>
          <p className="mt-4 text-sm leading-6 text-[#07111f]/70">
            可解释评分算法已经上线。下一代可升级 Elo、泊松分布与机器学习，
            但输出契约保持不变。
          </p>
          <Link to="/predictions" className="mt-6 inline-block text-sm font-black text-[#07111f]">
            查看模型输出 →
          </Link>
        </div>
      </section>
    </>
  );
}


/**
 * 作用：统一时间、阶段、状态和百分比显示。
 * 原因：避免每个组件各自翻译和格式化。
 * 交互：比赛卡片、详情页、淘汰赛和预测卡片。
 */
import type { MatchStatus } from "../types/api";

export const statusLabel: Record<MatchStatus, string> = {
  scheduled: "未开始",
  live: "进行中",
  finished: "已结束",
  postponed: "已延期",
  cancelled: "已取消",
};

const stageLabels: Record<string, string> = {
  group: "小组赛",
  round_of_32: "32 强",
  round_of_16: "16 强",
  quarter_final: "四分之一决赛",
  semi_final: "半决赛",
  final: "决赛",
};

export const formatStage = (stage: string) =>
  stageLabels[stage] ?? stage.replaceAll("_", " ");

export const formatDateTime = (value: string) =>
  new Intl.DateTimeFormat("zh-CN", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));

export const toPercent = (value: string | number | null) =>
  `${Math.round(Number(value ?? 0) * 100)}%`;


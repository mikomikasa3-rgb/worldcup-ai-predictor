/**
 * 作用：统一加载、错误与空数据提示。
 * 原因：API 尚无数据时页面仍然完整可读。
 * 交互：所有页面。
 */
import type { ReactNode } from "react";

interface Props {
  loading: boolean;
  error: string | null;
  empty: boolean;
  emptyText: string;
  children: ReactNode;
}

export function AsyncState({
  loading,
  error,
  empty,
  emptyText,
  children,
}: Props) {
  if (loading) {
    return <div className="state-card animate-pulse">正在读取赛事数据…</div>;
  }
  if (error) {
    return <div className="state-card border-rose-400/30 text-rose-200">{error}</div>;
  }
  if (empty) {
    return <div className="state-card">{emptyText}</div>;
  }
  return children;
}


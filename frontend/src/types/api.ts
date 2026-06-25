/**
 * 作用：定义与 FastAPI Schema 对应的 TypeScript 类型。
 * 原因：组件和请求层共享同一数据契约，减少字段拼写错误。
 * 交互：services、pages 和 components。
 */
export type MatchStatus =
  | "scheduled"
  | "live"
  | "finished"
  | "postponed"
  | "cancelled";

export interface Team {
  id: number;
  external_id?: string;
  name: string;
  country_code: string;
  flag_url: string | null;
  group_name?: string | null;
}

export interface Prediction {
  id: number;
  match_id: number;
  predicted_home_score: number;
  predicted_away_score: number;
  home_win_probability: string | number;
  away_win_probability: string | number;
  draw_probability: string | number | null;
  predicted_winner: Team | null;
  reason: string;
  reference_data: Record<string, unknown>;
  model_version: string;
  data_version: string;
  generated_at: string;
}

export interface Match {
  id: number;
  external_id: string;
  stage: string;
  group_name: string | null;
  home_team: Team | null;
  away_team: Team | null;
  half_time_home_score: number | null;
  half_time_away_score: number | null;
  home_score: number | null;
  away_score: number | null;
  status: MatchStatus;
  match_time: string;
  minute: number | null;
  winner_team: Team | null;
  data_updated_at: string;
  prediction?: Prediction | null;
}

export interface Standing {
  id: number;
  team: Team;
  group_name: string;
  played: number;
  wins: number;
  draws: number;
  losses: number;
  goals_for: number;
  goals_against: number;
  goal_difference: number;
  points: number;
  rank: number;
  updated_at: string;
}

export interface KnockoutMatch {
  match: Match;
  prediction: Prediction | null;
}

export interface KnockoutStage {
  stage: string;
  display_name: string;
  matches: KnockoutMatch[];
}

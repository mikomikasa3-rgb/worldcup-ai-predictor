/**
 * 作用：封装球队、比赛和淘汰赛请求。
 * 原因：页面只关心业务数据，不重复编写 URL 与 Axios 细节。
 * 交互：FastAPI /teams、/matches、/knockout。
 */
import { http } from "./http";
import type { KnockoutStage, Match, Team } from "../types/api";

export const getTeams = async (): Promise<Team[]> =>
  (await http.get<Team[]>("/teams")).data;

export const getMatches = async (): Promise<Match[]> =>
  (await http.get<Match[]>("/matches")).data;

export const getLiveMatches = async (): Promise<Match[]> =>
  (await http.get<Match[]>("/matches/live")).data;

export const getMatch = async (matchId: number): Promise<Match> =>
  (await http.get<Match>(`/matches/${matchId}`)).data;

export const getKnockout = async (): Promise<KnockoutStage[]> =>
  (await http.get<KnockoutStage[]>("/knockout")).data;


/** 作用：获取全部预测和单场预测。交互：FastAPI /predictions。 */
import { http } from "./http";
import type { Prediction } from "../types/api";

export const getPredictions = async (): Promise<Prediction[]> =>
  (await http.get<Prediction[]>("/predictions")).data;

export const getPrediction = async (
  matchId: number,
): Promise<Prediction> =>
  (await http.get<Prediction>(`/predictions/${matchId}`)).data;


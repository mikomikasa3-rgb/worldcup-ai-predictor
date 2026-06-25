/** 作用：获取世界杯积分榜。交互：FastAPI /standings。 */
import { http } from "./http";
import type { Standing } from "../types/api";

export const getStandings = async (): Promise<Standing[]> =>
  (await http.get<Standing[]>("/standings")).data;


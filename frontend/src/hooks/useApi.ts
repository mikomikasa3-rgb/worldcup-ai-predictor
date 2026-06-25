/**
 * 作用：管理异步请求的 loading、error 和 data 状态。
 * 原因：七个页面共享同一套简单请求流程，避免重复代码但不过度封装。
 * 交互：所有 API services 和页面。
 */
import { useEffect, useState } from "react";

export function useApi<T>(loader: () => Promise<T>, initialValue: T) {
  const [data, setData] = useState<T>(initialValue);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    loader()
      .then((value) => {
        if (active) setData(value);
      })
      .catch(() => {
        if (active) setError("暂时无法连接数据服务，请确认 FastAPI 已启动。");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [loader]);

  return { data, loading, error };
}


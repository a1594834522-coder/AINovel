import { useEffect, useRef } from 'react';
import { useNovelStore } from '../store/novelStore';
import { listChapters } from '../services/api';

type Options = {
  enabled?: boolean;
  intervalMs?: number; // 轮询间隔
  jitterPct?: number;  // 抖动百分比，避免齐步请求
};

/**
 * 实时更新 Hook（T038）：
 * - 周期性拉取全局线（updated_at 发生变化则更新 store）
 * - 检测章节数量变化，自动刷新章节列表
 */
export function useNovelUpdates(novelId?: string, opts: Options = {}) {
  const { fetchGlobalLines, setError, chapters, globalLines } = useNovelStore();
  const enabled = opts.enabled ?? true;
  const base = Math.max(1000, opts.intervalMs ?? 4000);
  const jitterPct = Math.min(0.5, Math.max(0, opts.jitterPct ?? 0.15));
  const timer = useRef<number | null>(null);
  const lastUpdatedRef = useRef<string | undefined>(globalLines?.updated_at);
  const lastChapterCountRef = useRef<number>(chapters.length);

  useEffect(() => {
    if (!novelId || !enabled) return;

    let cancelled = false;

    const loop = async () => {
      try {
        await fetchGlobalLines();
        if (cancelled) return;
        // 检测 updated_at 是否变化
        const nowUpdated = useNovelStore.getState().globalLines?.updated_at;
        if (nowUpdated && nowUpdated !== lastUpdatedRef.current) {
          lastUpdatedRef.current = nowUpdated;
        }
        // 检测章节数量变化（轻量策略：只拉取列表长度）
        const list = await listChapters(novelId);
        if (!cancelled && Array.isArray(list)) {
          const count = list.length;
          if (count !== lastChapterCountRef.current) {
            // 简单起见，直接写入 store 的 chapters
            useNovelStore.setState({ chapters: list });
            lastChapterCountRef.current = count;
          }
        }
      } catch (e: any) {
        setError(e?.message || '实时更新失败');
      } finally {
        if (!cancelled) scheduleNext();
      }
    };

    const scheduleNext = () => {
      const jitter = 1 + (Math.random() * 2 - 1) * jitterPct; // [1-j, 1+j]
      const delay = Math.floor(base * jitter);
      timer.current = window.setTimeout(loop, delay);
    };

    scheduleNext();
    return () => {
      cancelled = true;
      if (timer.current) window.clearTimeout(timer.current);
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [novelId, enabled, base]);
}

export default useNovelUpdates;


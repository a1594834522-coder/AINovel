import { useEffect, useRef } from 'react';
import { useNovelStore } from '../store/novelStore';
import { API_BASE } from '../services/config';

type Options = { enabled?: boolean };

/**
 * 通过 SSE 订阅后端事件，实时更新全局线与章节列表。
 */
export function useGlobalEvents(novelId?: string, opts: Options = {}) {
  const { setError } = useNovelStore();
  const enabled = opts.enabled ?? true;
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!novelId || !enabled) return;
    // 关闭轮询 Hook（如使用）可在调用层禁用 useNovelUpdates
    const url = `${API_BASE}/api/novel/${novelId}/global-lines/events`;
    const es = new EventSource(url, { withCredentials: false });
    esRef.current = es;

    es.onmessage = (e) => {
      try {
        const evt = JSON.parse(e.data);
        if (evt?.type === 'global_lines.update') {
          useNovelStore.setState({ globalLines: evt.data });
        } else if (evt?.type === 'chapter.created') {
          // 轻量更新章节列表（避免额外请求）
          const list = useNovelStore.getState().chapters || [];
          const exists = list.some((c: any) => c.id === evt.data?.id);
          if (!exists) {
            useNovelStore.setState({ chapters: [...list, evt.data] });
          }
        } else if (evt?.type === 'outline.update') {
          useNovelStore.setState({ outline: evt.data });
        }
      } catch (err: any) {
        // 忽略格式问题
      }
    };

    es.onerror = () => {
      setError('实时连接断开，正在重试…');
      // 由浏览器自动重连
    };

    return () => {
      es.close();
      esRef.current = null;
    };
  }, [novelId, enabled]);
}

export default useGlobalEvents;

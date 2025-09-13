import { useEffect, useMemo, useRef, useState } from 'react';
import { useNovelStore } from '../store/novelStore';
import { shouldVirtualize, calcWindow } from '../optimization/performance';
import { createOutlineBatch } from '../services/api';

export default function OutlineView() {
  const { outline, generateOutline, loading, error } = useNovelStore();
  const chapters = outline?.chapters || [];
  const ITEM_HEIGHT = 72;
  const VIEWPORT = 400;
  const total = chapters.length;
  const enableVirt = shouldVirtualize(total, ITEM_HEIGHT, VIEWPORT);

  const [scrollTop, setScrollTop] = useState(0);
  const index = Math.floor(scrollTop / ITEM_HEIGHT);
  const { start, end } = enableVirt ? calcWindow(index, total, ITEM_HEIGHT, VIEWPORT) : { start: 0, end: total };
  const topPad = enableVirt ? start * ITEM_HEIGHT : 0;
  const bottomPad = enableVirt ? (total - end) * ITEM_HEIGHT : 0;
  const visible = useMemo(() => chapters.slice(start, end), [chapters, start, end]);
  const ref = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const onScroll = () => setScrollTop(el.scrollTop);
    el.addEventListener('scroll', onScroll);
    return () => el.removeEventListener('scroll', onScroll);
  }, []);

  const generateNextBatch = async () => {
    const novelId = (useNovelStore.getState().novelId);
    if (!novelId) return;
    const last = chapters.length ? chapters[chapters.length - 1].chapter_number : 0;
    const start = last + 1;
    const data = await createOutlineBatch({ inspiration_id: novelId, start_chapter: start, count: 10 });
    // 用新批次替换当前展示（保持简洁）；也可扩展为合并显示
    useNovelStore.setState({ outline: data });
  };

  return (
    <div className="stack">
      <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
        <button onClick={()=>generateOutline({ complexity: 'medium', pacing: 'balanced' })} disabled={loading} className="btn primary">生成 1-10 章大纲</button>
        <button onClick={generateNextBatch} disabled={loading || !useNovelStore.getState().novelId} className="btn">生成下一批（+10章）</button>
        <span className="badge">当前展示：{chapters.length} 章</span>
      </div>
      {error && <p className="muted" style={{color:'var(--danger)'}}>{error}</p>}
      {outline && (
        <div>
          <p className="text-gray-700">章节数：{outline.target_chapters || chapters.length}</p>
          <div ref={ref} style={{ maxHeight: VIEWPORT, overflowY: 'auto' }}>
            {enableVirt && <div style={{ height: topPad }} />}
            <ol className="list-decimal pl-5">
              {visible.map((c: any) => (
                <li key={c.chapter_number} style={{ minHeight: ITEM_HEIGHT - 24, padding:'8px 0' }}>
                  <div className="title" style={{fontSize:14}}>{c.title}</div>
                  <div className="muted" style={{fontSize:13}}>{c.summary}</div>
                </li>
              ))}
            </ol>
            {enableVirt && <div style={{ height: bottomPad }} />}
          </div>
        </div>
      )}
    </div>
  );
}

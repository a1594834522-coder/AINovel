import { useEffect, useMemo, useRef, useState } from 'react';
import { useNovelStore } from '../store/novelStore';
import { shouldVirtualize, calcWindow } from '../optimization/performance';

export default function ChapterReader() {
  const { chapters, writeNextChapter, loading, error } = useNovelStore();
  const ITEM_HEIGHT = 220; // 估算每个章节卡片高度
  const VIEWPORT = 600;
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

  return (
    <div className="stack">
      <div style={{display:'flex',gap:8}}>
        <button onClick={writeNextChapter} disabled={loading} className="btn primary">生成下一章</button>
        <span className="badge">已生成 {chapters.length} 章</span>
      </div>
      {error && <p className="muted" style={{color:'var(--danger)'}}>{error}</p>}

      <div ref={ref} style={{ maxHeight: VIEWPORT, overflowY: 'auto' }}>
        {enableVirt && <div style={{ height: topPad }} />}
        <div className="stack">
          {visible.map((c) => (
            <article key={c.id} className="card" style={{ minHeight: ITEM_HEIGHT - 24 }}>
              <div className="card-h"><div className="title">第{c.chapter_number}章 · {c.title}</div></div>
              <div className="card-b"><p className="whitespace-pre-wrap" style={{fontSize:14,lineHeight:1.7}}>{c.content}</p></div>
            </article>
          ))}
        </div>
        {enableVirt && <div style={{ height: bottomPad }} />}
      </div>
    </div>
  );
}
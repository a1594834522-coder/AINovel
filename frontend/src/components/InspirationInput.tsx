import { useState } from 'react';
import { useNovelStore } from '../store/novelStore';

export default function InspirationInput() {
  const [hero, setHero] = useState('萧炎');
  const [idea, setIdea] = useState('一个关于少年在强者为尊的大陆缓慢成长为传奇的故事。');
  const [totalChapters, setTotalChapters] = useState(10);
  const { createInspiration, novelId, loading, error } = useNovelStore();

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const title = `${hero}的故事`;
    const description = idea;
    const seeds = { characters: [{ name: hero, description: '主角' }] };
    await createInspiration({ title, description, target_chapters: totalChapters, seeds });
  };

  return (
    <div className="stack">
      <form onSubmit={onSubmit} className="stack">
        <input className="input" placeholder="主角名（例如：萧炎）" value={hero} onChange={e=>setHero(e.target.value)} />
        <textarea className="textarea" rows={4} placeholder="灵感（一句或一段，描述这本书的基调与核心冲突）" value={idea} onChange={e=>setIdea(e.target.value)} />
        <div className="input-group">
          <label htmlFor="totalChapters" className="muted">总章节数：</label>
          <input
            id="totalChapters"
            type="number"
            min="1"
            max="100"
            className="input"
            value={totalChapters}
            onChange={e=>setTotalChapters(Math.max(1, Math.min(100, parseInt(e.target.value) || 10)))}
            style={{width: '100px'}}
          />
          <span className="muted" style={{fontSize: '12px'}}>总章数影响故事节奏，数值越大剧情发展越慢</span>
        </div>
        <div style={{display:'flex',gap:8}}>
          <button disabled={loading || !hero.trim() || !idea.trim()} className="btn primary">创建灵感并开始</button>
          {novelId && <span className="badge">已创建：{novelId}</span>}
        </div>
      </form>
      {error && <p className="muted" style={{color:'var(--danger)'}}>{error}</p>}
    </div>
  );
}

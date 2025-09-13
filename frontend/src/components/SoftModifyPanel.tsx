import { useState } from 'react';
import { useNovelStore } from '../store/novelStore';
import { postGlobalLinesPrompt } from '../services/api';

export default function SoftModifyPanel() {
  const { novelId, loading } = useNovelStore();
  const [text, setText] = useState('');
  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!novelId || !text.trim()) return;
    await postGlobalLinesPrompt(novelId, { prompt: text.trim() });
    setText('');
  };
  return (
    <form onSubmit={onSubmit} className="stack">
      <textarea className="textarea" rows={3} placeholder="对后续剧情的软提示（例如：主角在第10章前获得一柄重尺）" value={text} onChange={e=>setText(e.target.value)} />
      <div style={{display:'flex',gap:8}}>
        <button className="btn primary" disabled={!novelId || loading || !text.trim()}>提交软修改</button>
        <span className="muted" style={{fontSize:12}}>提示会影响未创作章节的大纲与后续创作，但不破坏已发布内容</span>
      </div>
    </form>
  );
}


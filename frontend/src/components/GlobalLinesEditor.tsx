import { useEffect, useState } from 'react';
import { useNovelStore } from '../store/novelStore';
import { postGlobalLinesPrompt } from '../services/api';
import useGlobalEvents from '../hooks/useGlobalEvents';
import TimelineView from './TimelineView';
import CharacterPanel from './CharacterPanel';
import CandidateReview from './CandidateReview';

export default function GlobalLinesEditor() {
  const { novelId, globalLines, fetchGlobalLines, updateGlobalLines, loading, error } = useNovelStore();
  const [worldSummary, setWorldSummary] = useState('');
  const [prompt, setPrompt] = useState('');
  const [target, setTarget] = useState<'worldline'|'characterline'|'relationshipline'>('worldline');

  useGlobalEvents(novelId, { enabled: true });

  useEffect(()=>{ if (!globalLines) fetchGlobalLines(); }, []);
  useEffect(()=>{ if (globalLines) setWorldSummary(globalLines.worldline?.summary || ''); }, [globalLines]);

  const onSave = async () => {
    await updateGlobalLines({
      worldline: { summary: worldSummary, key_events: [], settings: [], timeline: [] },
      characterline: { main_characters: [], supporting_characters: [], character_relationships: [] },
      relationshipline: { relationships: [], development_arcs: [], emotional_themes: [] },
    });
  };

  const onPrompt = async () => {
    if (!novelId || !prompt.trim()) return;
    await postGlobalLinesPrompt(novelId, { prompt, target });
    setPrompt('');
  };

  return (
    <div className="p-4 space-y-3">
      <h2 className="text-xl font-semibold">全局线编辑器</h2>
      <textarea className="border p-2 w-full" placeholder="世界观概要" value={worldSummary} onChange={e=>setWorldSummary(e.target.value)} />
      <button onClick={onSave} disabled={loading} className="bg-teal-600 text-white px-3 py-1 rounded">保存</button>
      {error && <p className="text-red-600">{error}</p>}
      {globalLines && (
        <p className="text-gray-700 text-sm">已更新：{new Date(globalLines.updated_at).toLocaleString()}</p>
      )}
      <div className="mt-4 space-y-2">
        <h3 className="font-medium">提示软修改</h3>
        <div className="flex items-center gap-2">
          <select className="border p-1" value={target} onChange={e=>setTarget(e.target.value as any)}>
            <option value="worldline">世界线</option>
            <option value="characterline">人物线</option>
            <option value="relationshipline">关系线</option>
          </select>
          <input className="border p-2 flex-1" placeholder="例如：主角在第5章前获得新的动机……" value={prompt} onChange={e=>setPrompt(e.target.value)} />
          <button className="bg-indigo-600 text-white px-3 py-1 rounded" disabled={loading} onClick={onPrompt}>提交提示</button>
        </div>
      </div>
      <TimelineView />
      <CharacterPanel />
      <CandidateReview />
    </div>
  );
}

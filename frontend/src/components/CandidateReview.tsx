import { useEffect, useState, useMemo } from 'react';
import { useNovelStore } from '../store/novelStore';
import { listCandidates, approveCandidate, rejectCandidate } from '../services/api';

type Cand = { id: string; type: 'character'|'relationship'; payload: any; created_at: string };

export default function CandidateReview() {
  const { novelId } = useNovelStore();
  const [list, setList] = useState<Cand[]>([]);
  const [tab, setTab] = useState<'character'|'relationship'>('character');
  const [loading, setLoading] = useState(false);
  const refresh = async () => {
    if (!novelId) return;
    setLoading(true);
    try {
      const data = await listCandidates(novelId, undefined as any);
      setList(data as any);
    } finally { setLoading(false); }
  };
  useEffect(()=>{ refresh(); }, [novelId]);

  const filtered = useMemo(()=> list.filter(x=> x.type===tab && (x as any).status !== 'approved'), [list, tab]);

  const onApprove = async (id: string) => {
    if (!novelId) return;
    await approveCandidate(novelId, id);
    await refresh();
  };
  const onReject = async (id: string) => {
    if (!novelId) return;
    const reason = window.prompt('拒绝原因（可选）') || undefined;
    await rejectCandidate(novelId, id, reason);
    await refresh();
  };

  if (!novelId) return null;

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-lg font-semibold">候选审核队列</h3>
        <div className="inline-flex border rounded overflow-hidden text-sm">
          {(['character','relationship'] as const).map(k=> (
            <button key={k} onClick={()=>setTab(k)} className={(tab===k?'bg-teal-600 text-white':'bg-white text-gray-700') + ' px-2 py-1 border-r last:border-0'}>
              {k==='character'?'人物': '关系'}
            </button>
          ))}
        </div>
        <button className="text-sm text-gray-600" onClick={refresh} disabled={loading}>刷新</button>
      </div>
      {filtered.length===0 && <p className="text-gray-500 text-sm">暂无待审核的{tab==='character'?'人物':'关系'}候选。</p>}
      <ul className="space-y-2">
        {filtered.map((c)=> (
          <li key={c.id} className="border rounded p-3">
            {tab==='character' ? <CharacterCard c={c} /> : <RelCard c={c} />}
            <div className="mt-2 flex gap-2">
              <button className="bg-green-600 text-white px-2 py-1 rounded text-sm" onClick={()=>onApprove(c.id)}>合并（批准）</button>
              <button className="bg-red-600 text-white px-2 py-1 rounded text-sm" onClick={()=>onReject(c.id)}>拒绝</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

function CharacterCard({ c }: { c: Cand }) {
  const p = c.payload || {};
  return (
    <div>
      <div className="font-medium">{p.name || '（未命名）'}</div>
      {p.description && <p className="text-sm text-gray-700">{p.description}</p>}
      <div className="text-xs text-gray-600 mt-1">战力 {p.power ?? 0} · 智力 {p.intelligence ?? 0} · 财富 {p.wealth ?? 0}</div>
      {!!(p.items?.length) && <div className="text-xs text-gray-700">物品：{p.items.join('、')}</div>}
    </div>
  );
}

function RelCard({ c }: { c: Cand }) {
  const p = c.payload || {};
  return (
    <div className="text-sm text-gray-700">
      <div><span className="font-medium">{p.character1}</span> —[{p.relationship_type}]→ <span className="font-medium">{p.character2}</span></div>
      {p.description && <div className="text-xs">{p.description}</div>}
    </div>
  );
}


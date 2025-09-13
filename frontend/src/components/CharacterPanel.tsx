import { useMemo, useState } from 'react';
import { useNovelStore } from '../store/novelStore';
import { patchCharacterStats } from '../services/api';

export default function CharacterPanel() {
  const { novelId, globalLines } = useNovelStore();
  const list = useMemo(() => (
    (globalLines?.characterline?.main_characters || []) as any[]
  ), [globalLines]);

  if (!list.length) return null;

  return (
    <div className="mt-6">
      <h3 className="text-lg font-semibold mb-2">人物信息</h3>
      <div className="grid md:grid-cols-2 gap-3">
        {list.map((c, i) => (
          <div key={i} className="border rounded p-3">
            <div className="flex items-center justify-between">
              <div className="font-medium">{c.name}</div>
              <div className="text-xs text-gray-500">战力 {c.power ?? 0} · 智力 {c.intelligence ?? 0} · 财富 {c.wealth ?? 0}</div>
            </div>
            {c.description && (
              <p className="text-sm text-gray-700 mt-1">{c.description}</p>
            )}
            {!!(c.items?.length) && (
              <div className="text-xs text-gray-700 mt-1">物品：{(c.items || []).join('、')}</div>
            )}
            <div className="flex flex-wrap gap-2 mt-3 text-xs">
              {[
                {k:'power', label:'战力'},
                {k:'intelligence', label:'智力'},
                {k:'wealth', label:'财富'},
              ].map(({k,label}) => (
                <div key={k} className="flex items-center gap-1 border rounded px-1.5 py-0.5">
                  <span className="text-gray-600">{label}</span>
                  <button className="bg-gray-100 px-1 rounded" onClick={async()=> novelId && await patchCharacterStats(novelId, { name: c.name, [`${k}_delta` as any]: -5 } as any)}>-5</button>
                  <button className="bg-gray-100 px-1 rounded" onClick={async()=> novelId && await patchCharacterStats(novelId, { name: c.name, [`${k}_delta` as any]: +5 } as any)}>+5</button>
                </div>
              ))}
            </div>
            <ItemEditor name={c.name} items={c.items || []} novelId={novelId} />
          </div>
        ))}
      </div>
    </div>
  );
}

function ItemEditor({ name, items, novelId }: { name: string; items: string[]; novelId?: string }) {
  const [text, setText] = useState('');
  if (!novelId) return null;
  return (
    <div className="mt-3 text-xs">
      <div className="flex items-center gap-2">
        <input className="border px-2 py-1 flex-1" placeholder="新增物品/法宝" value={text} onChange={e=>setText(e.target.value)} />
        <button className="bg-indigo-600 text-white px-2 py-1 rounded" onClick={async()=>{
          if (!text.trim()) return; await patchCharacterStats(novelId, { name, add_items: [text.trim()] }); setText('');
        }}>添加</button>
      </div>
      {items.length>0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {items.map((it,i)=> (
            <span key={i} className="inline-flex items-center gap-1 bg-gray-100 px-2 py-0.5 rounded">
              {it}
              <button className="text-red-600" title="移除" onClick={async()=>{
                await patchCharacterStats(novelId, { name, remove_items: [it] });
              }}>×</button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

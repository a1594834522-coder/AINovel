import { useMemo } from 'react';
import { useNovelStore } from '../store/novelStore';

export default function CharacterInfo() {
  const { globalLines } = useNovelStore();
  const mains = useMemo(()=> (globalLines?.characterline?.main_characters || []) as any[], [globalLines]);
  const sups = useMemo(()=> (globalLines?.characterline?.supporting_characters || []) as any[], [globalLines]);
  if (!mains.length && !sups.length) return <p className="muted">暂无人物信息。</p>;
  return (
    <div className="stack">
      {!!mains.length && (
        <section>
          <div className="title" style={{fontSize:16}}>主要角色</div>
          <div className="row cols-2" style={{marginTop:8}}>
            {mains.map((c,i)=> <Card key={i} c={c} />)}
          </div>
        </section>
      )}
      {!!sups.length && (
        <section>
          <div className="title" style={{fontSize:16}}>配角</div>
          <div className="row cols-2" style={{marginTop:8}}>
            {sups.map((c,i)=> <Card key={i} c={c} />)}
          </div>
        </section>
      )}
    </div>
  );
}

function Card({ c }: { c:any }){
  return (
    <div className="card">
      <div className="card-h"><div className="title" style={{fontSize:14}}>{c.name}</div></div>
      <div className="card-b">
        {c.description && <p className="muted" style={{whiteSpace:'pre-wrap'}}>{c.description}</p>}
        <div className="muted" style={{fontSize:12,marginTop:8}}>战力 {c.power ?? 0} · 智力 {c.intelligence ?? 0} · 财富 {c.wealth ?? 0}</div>
        {!!(c.items?.length) && <div className="muted" style={{fontSize:12,marginTop:4}}>物品：{(c.items||[]).join('、')}</div>}
      </div>
    </div>
  );
}


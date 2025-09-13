import InspirationInput from './InspirationInput';
import OutlineView from './OutlineView';
import ChapterReader from './ChapterReader';
import CharacterInfo from './CharacterInfo';
import SoftModifyPanel from './SoftModifyPanel';
import { useState, useEffect } from 'react';
import useGlobalEvents from '../hooks/useGlobalEvents';
import { useNovelStore } from '../store/novelStore';

export default function CreationControl() {
  const { novelId, restoreFromStorage, clearStorage } = useNovelStore();
  useGlobalEvents(novelId, { enabled: true });
  const [open, setOpen] = useState({ insp:true, outline:true, chapter:true, gl:true });
  const [hasRestored, setHasRestored] = useState(false);
  const toggle = (k: keyof typeof open) => setOpen(s=> ({...s, [k]: !s[k]}));
  const Chevron = ({up}:{up:boolean}) => <span className={`chevron ${up?'up':'down'}`}>▾</span>;

  // 页面加载时尝试恢复数据
  useEffect(() => {
    if (!hasRestored && !novelId) {
      restoreFromStorage().finally(() => setHasRestored(true));
    }
  }, [hasRestored, novelId, restoreFromStorage]);
  return (
    <div className="row cols-2">
      <section className="card">
        <div className="card-h">
          <div className="title">灵感与初始化</div>
          <div style={{display:'flex',gap:8,alignItems:'center'}}>
            <button className="btn" onClick={()=>toggle('insp')}><Chevron up={open.insp} />{open.insp?'收起':'展开'}</button>
            {novelId && (
              <button 
                className="btn secondary" 
                onClick={() => {
                  if (confirm('确定要清空当前创作数据，重新开始吗？')) {
                    clearStorage();
                  }
                }}
                title="清空当前数据，重新开始创作"
              >
                新创作
              </button>
            )}
          </div>
        </div>
        <div className={`collapse-wrap ${open.insp?'':'closed'}`}><div className="collapse-inner card-b"><InspirationInput /></div></div>
      </section>

      <section className="card">
        <div className="card-h">
          <div className="title">大纲</div>
          <button className="btn" onClick={()=>toggle('outline')}><Chevron up={open.outline} />{open.outline?'收起':'展开'}</button>
        </div>
        <div className={`collapse-wrap ${open.outline?'':'closed'}`}><div className="collapse-inner card-b"><OutlineView /></div></div>
      </section>

      <section className="card" style={{gridColumn:'1 / -1'}}>
        <div className="card-h">
          <div className="title">章节创作</div>
          <button className="btn" onClick={()=>toggle('chapter')}><Chevron up={open.chapter} />{open.chapter?'收起':'展开'}</button>
        </div>
        <div className={`collapse-wrap ${open.chapter?'':'closed'}`}><div className="collapse-inner card-b"><ChapterReader /></div></div>
      </section>

      <section className="card" style={{gridColumn:'1 / -1'}}>
        <div className="card-h">
          <div className="title">人物信息</div>
          <button className="btn" onClick={()=>toggle('gl')}><Chevron up={open.gl} />{open.gl?'收起':'展开'}</button>
        </div>
        <div className={`collapse-wrap ${open.gl?'':'closed'}`}><div className="collapse-inner card-b"><CharacterInfo /></div></div>
      </section>

      <section className="card" style={{gridColumn:'1 / -1'}}>
        <div className="card-h"><div className="title">提示软修改</div></div>
        <div className="card-b"><SoftModifyPanel /></div>
      </section>
    </div>
  );
}

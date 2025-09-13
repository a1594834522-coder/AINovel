import { useMemo, useState } from 'react';
import { useNovelStore } from '../store/novelStore';

type SoftPrompt = { start: number; text: string };

function parseSoftPrompts(instr?: string | null): SoftPrompt[] {
  if (!instr) return [];
  const lines = instr.split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
  const out: SoftPrompt[] = [];
  for (const line of lines) {
    const m = line.match(/soft-prompt@(\d+)\+\s*:\s*(.+)/i);
    if (m) {
      out.push({ start: parseInt(m[1], 10) || 1, text: m[2] });
    }
  }
  return out.sort((a, b) => a.start - b.start);
}

export default function TimelineView() {
  const { globalLines, outline } = useNovelStore();

  const prompts = useMemo(() => parseSoftPrompts(outline?.additional_instructions as any), [outline]);
  const [tab, setTab] = useState<'world'|'character'|'relationship'>('world');
  const [selectedPromptIdx, setSelectedPromptIdx] = useState<number | null>(null);
  const selectedPrompt = selectedPromptIdx != null ? prompts[selectedPromptIdx] : null;
  const selectedStart = selectedPrompt?.start ?? null;

  // 世界线
  const worldItems = (globalLines?.worldline?.timeline || []) as Array<any>;

  // 人物线：从 notes 里解析 “章节N”
  const charNotes: string[] = (globalLines?.characterline?.notes || []) as any;
  const charItems = charNotes
    .map((t) => {
      const m = String(t).match(/章节(\d+)/);
      const n = m ? parseInt(m[1], 10) : undefined;
      return n ? { chapter_number: n, title: '人物推进', note: t } : null;
    })
    .filter(Boolean) as any[];

  // 关系线：development_arcs
  const relItems = ((globalLines?.relationshipline?.development_arcs || []) as any[])
    .map((x) => ({ chapter_number: x.chapter, title: '关系推进', note: x.note }))
    .filter((x) => !!x.chapter_number);

  const items = tab === 'world' ? worldItems : tab === 'character' ? charItems : relItems;

  const legend = (
    <div className="flex flex-wrap items-center gap-3 text-xs text-gray-600">
      <span>筛选提示：</span>
      <select
        className="border p-1"
        value={selectedPromptIdx != null ? String(selectedPromptIdx) : ''}
        onChange={(e) => {
          const v = e.target.value;
          setSelectedPromptIdx(v === '' ? null : parseInt(v, 10));
        }}
      >
        <option value="">全部</option>
        {prompts.map((p, i) => (
          <option key={i} value={i}>
            @{p.start}+：{p.text.slice(0, 18)}{p.text.length > 18 ? '…' : ''}
          </option>
        ))}
      </select>
      <span className="ml-4">维度：</span>
      <div className="inline-flex border rounded overflow-hidden">
        {([
          {k:'world', name:'世界线'},
          {k:'character', name:'人物线'},
          {k:'relationship', name:'关系线'},
        ] as any[]).map(({k,name}) => (
          <button
            key={k}
            onClick={()=>setTab(k)}
            className={(tab===k? 'bg-teal-600 text-white':'bg-white text-gray-700') + ' px-2 py-1 text-xs border-r last:border-0'}
          >{name}</button>
        ))}
      </div>
      {selectedStart && (
        <span className="text-amber-700">高亮：第 {selectedStart} 章及以后</span>
      )}
    </div>
  );

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-lg font-semibold">
          {tab==='world' && '世界线 Timeline'}
          {tab==='character' && '人物线 Timeline'}
          {tab==='relationship' && '关系线 Timeline'}
        </h3>
        {legend}
      </div>
      {items.length === 0 && <p className="text-gray-500">暂无时间线。</p>}
      <ul className="space-y-2">
        {items.map((it: any, idx: number) => {
          const n = Number(it?.chapter_number ?? 0);
          const activePrompts = prompts.filter((p) => p.start <= n);
          const highlight = selectedStart ? n >= selectedStart : false;

          return (
            <li key={idx} className={(highlight? 'border-amber-400 ring-1 ring-amber-200 ':'') + ' border rounded p-3'}>
              <div className="flex items-center gap-3">
                <span className="text-sm text-gray-600">第{n}章</span>
                <span className="font-medium">{it?.title || '（无标题）'}</span>
                {activePrompts.length > 0 && (
                  <span className="text-xs bg-amber-100 text-amber-800 px-2 py-0.5 rounded">
                    提示整合生效 × {activePrompts.length}
                  </span>
                )}
              </div>

              {/* 摘要 / 提示 */}
              {tab==='world' && it?.summary_hint && (
                <p className="text-sm text-gray-700 mt-1 line-clamp-3">{it.summary_hint}</p>
              )}
              {tab!=='world' && it?.note && (
                <p className="text-sm text-gray-700 mt-1 line-clamp-3">{it.note}</p>
              )}

              {/* 摘要差异对比（从大纲中取） */}
              {tab==='world' && (
                <DetailsDiff chapterNumber={n} />
              )}

              {activePrompts.length > 0 && (
                <details className="mt-2">
                  <summary className="text-xs text-gray-600 cursor-pointer">查看生效提示</summary>
                  <ul className="mt-1 list-disc list-inside text-xs text-gray-700 space-y-1">
                    {activePrompts.map((p, i) => (
                      <li key={i}>@{p.start}+：{p.text}</li>
                    ))}
                  </ul>
                </details>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function DetailsDiff({ chapterNumber }: { chapterNumber: number }) {
  const { outline } = useNovelStore();
  const chapter = outline?.chapters?.find?.((c: any)=> Number(c?.chapter_number)===Number(chapterNumber));
  if (!chapter) return null;
  const summary: string = chapter.summary || '';
  const lines = summary.split(/\r?\n/);
  const added = lines.filter((l)=> l.trim().startsWith('【提示整合】'));
  const base = lines.filter((l)=> !l.trim().startsWith('【提示整合】')).join('\n');
  if (!added.length) return null;
  return (
    <details className="mt-2">
      <summary className="text-xs text-gray-600 cursor-pointer">摘要对比（软修改前/后）</summary>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs mt-2">
        <div>
          <div className="font-medium text-gray-700">之前（基础摘要）</div>
          <pre className="whitespace-pre-wrap bg-gray-50 p-2 rounded border text-gray-700">{base || '—'}</pre>
        </div>
        <div>
          <div className="font-medium text-gray-700">之后（含提示整合）</div>
          <pre className="whitespace-pre-wrap bg-green-50 p-2 rounded border border-green-200 text-gray-800">{summary}</pre>
          <div className="mt-1 text-green-700">新增：{added.map((a,i)=>(<span key={i} className="inline-block bg-green-100 px-1 mr-1 rounded">{a.replace('【提示整合】','')}</span>))}</div>
        </div>
      </div>
    </details>
  );
}

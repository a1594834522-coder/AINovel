import { create } from 'zustand';
import { createInspiration, createOutline, createChapter, getGlobalLines, putGlobalLines, listChapters, getOutlinesByInspiration } from '../services/api';

// localStorage 键名
const STORAGE_KEYS = {
  NOVEL_ID: 'ainovel_novel_id',
  LAST_ACTIVE: 'ainovel_last_active',
};

type Outline = { id: string; chapters: any[]; target_chapters: number; additional_instructions?: string } | null;
type Chapter = { id: string; chapter_number: number; title: string; content: string };

type GlobalLines = {
  worldline: any; characterline: any; relationshipline: any; updated_at: string;
} | null;

type State = {
  loading: boolean;
  error?: string;
  novelId?: string;
  outline: Outline;
  chapters: Chapter[];
  globalLines: GlobalLines;
};

type Actions = {
  setError: (e?: string) => void;
  createInspiration: (p: { title: string; description: string; target_chapters: number; seeds?: any }) => Promise<void>;
  generateOutline: (p?: { complexity?: 'simple'|'medium'|'complex'; pacing?: 'slow'|'balanced'|'fast' }) => Promise<void>;
  writeNextChapter: () => Promise<void>;
  fetchGlobalLines: () => Promise<void>;
  updateGlobalLines: (payload: { worldline: any; characterline: any; relationshipline: any }) => Promise<void>;
  fetchChapters: () => Promise<void>;
  restoreFromStorage: () => Promise<void>;
  clearStorage: () => void;
};

export const useNovelStore = create<State & Actions>((set, get) => ({
  loading: false,
  outline: null,
  chapters: [],
  globalLines: null,

  setError: (e) => set({ error: e }),

  createInspiration: async (p) => {
    set({ loading: true, error: undefined });
    try {
      const insp = await createInspiration(p);
      set({ novelId: insp.id });
      // 存储到localStorage以便页面恢复
      localStorage.setItem(STORAGE_KEYS.NOVEL_ID, insp.id);
      localStorage.setItem(STORAGE_KEYS.LAST_ACTIVE, Date.now().toString());
      // 初始化一个包含target_chapters的大纲状态
      set({ 
        outline: { 
          id: 'temp', 
          chapters: [], 
          target_chapters: p.target_chapters 
        } 
      });
      // 立刻取全局线作为"全局变量"，前端马上显示
      const lines = await getGlobalLines(insp.id);
      set({ globalLines: lines });
    } catch (e: any) {
      set({ error: e?.message || '创建灵感失败' });
    } finally { set({ loading: false }); }
  },

  generateOutline: async (opts) => {
    const { novelId } = get();
    if (!novelId) return set({ error: '请先创建灵感' });
    set({ loading: true, error: undefined });
    try {
      const outline = await createOutline({
        inspiration_id: novelId,
        target_chapters: get().outline?.target_chapters || 10,
        complexity: opts?.complexity || 'medium',
        pacing: opts?.pacing || 'balanced',
      });
      set({ outline });
    } catch (e: any) {
      set({ error: e?.message || '生成大纲失败' });
    } finally { set({ loading: false }); }
  },

  writeNextChapter: async () => {
    const { novelId, outline, chapters } = get();
    if (!novelId || !outline) return set({ error: '缺少小说或大纲' });
    const nextNo = chapters.length + 1;
    set({ loading: true, error: undefined });
    try {
      const chap = await createChapter(novelId, { outline_id: outline.id, chapter_number: nextNo });
      set({ chapters: [...chapters, chap] });
    } catch (e: any) {
      set({ error: e?.message || '创作章节失败' });
    } finally { set({ loading: false }); }
  },

  fetchGlobalLines: async () => {
    const { novelId } = get();
    if (!novelId) return set({ error: '缺少小说 ID' });
    set({ loading: true, error: undefined });
    try {
      const lines = await getGlobalLines(novelId);
      set({ globalLines: lines });
    } catch (e: any) {
      set({ error: e?.message || '获取全局线失败' });
    } finally { set({ loading: false }); }
  },

  updateGlobalLines: async (payload) => {
    const { novelId } = get();
    if (!novelId) return set({ error: '缺少小说 ID' });
    set({ loading: true, error: undefined });
    try {
      const lines = await putGlobalLines(novelId, payload);
      set({ globalLines: lines });
    } catch (e: any) {
      set({ error: e?.message || '更新全局线失败' });
    } finally { set({ loading: false }); }
  },

  fetchChapters: async () => {
    const { novelId } = get();
    if (!novelId) return set({ error: '缺少小说 ID' });
    set({ loading: true, error: undefined });
    try {
      const list = await listChapters(novelId);
      // 按章节号排序以确保有序
      list.sort?.((a: any, b: any) => (a.chapter_number ?? 0) - (b.chapter_number ?? 0));
      set({ chapters: list });
    } catch (e: any) {
      set({ error: e?.message || '获取章节列表失败' });
    } finally { set({ loading: false }); }
  },

  restoreFromStorage: async () => {
    const storedNovelId = localStorage.getItem(STORAGE_KEYS.NOVEL_ID);
    if (!storedNovelId) {
      // 没有存储的数据，什么都不做
      return;
    }

    set({ loading: true, error: undefined });
    try {
      // 1. 恢复 novelId
      set({ novelId: storedNovelId });

      // 2. 恢复全局线
      try {
        const lines = await getGlobalLines(storedNovelId);
        set({ globalLines: lines });
      } catch (e) {
        console.warn('恢复全局线失败:', e);
      }

      // 3. 恢复大纲
      try {
        const outlines = await getOutlinesByInspiration(storedNovelId);
        if (outlines && outlines.length > 0) {
          // 取最新的大纲
          const latestOutline = outlines[0]; // 假设按创建时间排序，第一个是最新的
          set({ outline: latestOutline });
        }
      } catch (e) {
        console.warn('恢复大纲失败:', e);
      }

      // 4. 恢复章节列表
      try {
        const chapters = await listChapters(storedNovelId);
        chapters.sort?.((a: any, b: any) => (a.chapter_number ?? 0) - (b.chapter_number ?? 0));
        set({ chapters });
      } catch (e) {
        console.warn('恢复章节列表失败:', e);
      }

      // 5. 更新最后活动时间
      localStorage.setItem(STORAGE_KEYS.LAST_ACTIVE, Date.now().toString());
      
    } catch (e: any) {
      console.error('从存储恢复失败:', e);
      // 如果恢复失败，清除存储避免下次继续尝试
      localStorage.removeItem(STORAGE_KEYS.NOVEL_ID);
      localStorage.removeItem(STORAGE_KEYS.LAST_ACTIVE);
      set({ error: '恢复创作数据失败，请重新开始' });
    } finally { 
      set({ loading: false }); 
    }
  },

  clearStorage: () => {
    localStorage.removeItem(STORAGE_KEYS.NOVEL_ID);
    localStorage.removeItem(STORAGE_KEYS.LAST_ACTIVE);
    // 重置store状态
    set({ 
      novelId: undefined,
      outline: null,
      chapters: [],
      globalLines: null,
      error: undefined
    });
  },
}));

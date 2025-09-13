/**
 * 前端渲染优化占位（T058）
 *
 * - 简单的虚拟列表判定与窗口计算（不依赖第三方库）
 * - 批量状态更新与稳定依赖提示
 */

export function shouldVirtualize(total: number, itemHeight = 56, viewportHeight = 600) {
  const threshold = Math.ceil(viewportHeight / itemHeight) * 4; // 4 屏阈值
  return total > threshold;
}

export function calcWindow(index: number, total: number, itemHeight = 56, viewportHeight = 600) {
  const visible = Math.ceil(viewportHeight / itemHeight) + 6; // 3 上下缓冲
  let start = Math.max(0, index - Math.ceil(visible / 2));
  let end = Math.min(total, start + visible);
  if (end - start < visible) start = Math.max(0, end - visible);
  return { start, end };
}

/**
 * 建议：在大列表渲染时结合 React.memo 与 key 稳定化，减少重渲染。
 */
export const PerfHints = {
  stableKeys: '确保列表项 key 稳定，避免因 key 变化导致整项重渲染',
  memo: '对纯展示子项使用 React.memo，并将 props 限定为原子值或稳定引用',
  batchState: '批量更新状态（例如一次 setState 合并对象），减少提交次数',
};


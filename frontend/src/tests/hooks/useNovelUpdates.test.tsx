import { renderHook, act } from '@testing-library/react';
import { useNovelUpdates } from '../../hooks/useNovelUpdates';

jest.useFakeTimers();

const mockFetchGlobal = jest.fn();
const mockSetError = jest.fn();

jest.mock('../../store/novelStore', () => ({
  useNovelStore: () => ({
    fetchGlobalLines: mockFetchGlobal,
    setError: mockSetError,
    chapters: [],
    globalLines: { updated_at: new Date(0).toISOString() },
  }),
}));

jest.mock('../../services/api', () => ({
  listChapters: jest.fn(async () => []),
}));

describe('useNovelUpdates', () => {
  it('schedules polling when enabled', () => {
    renderHook(() => useNovelUpdates('nid', { intervalMs: 1000, jitterPct: 0 }));
    // 初次调用不会立即执行 fetch，推进定时器触发
    act(() => {
      jest.advanceTimersByTime(1000);
    });
    expect(mockFetchGlobal).toHaveBeenCalled();
  });
});


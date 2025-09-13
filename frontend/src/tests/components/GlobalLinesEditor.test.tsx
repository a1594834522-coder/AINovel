import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import GlobalLinesEditor from '../../components/GlobalLinesEditor';

const mockFetch = jest.fn();
const mockUpdate = jest.fn();

jest.mock('../../store/novelStore', () => ({
  useNovelStore: () => ({
    globalLines: { worldline: { summary: '' }, characterline: {}, relationshipline: {}, updated_at: new Date().toISOString() },
    fetchGlobalLines: mockFetch,
    updateGlobalLines: mockUpdate,
    loading: false,
    error: undefined,
  }),
}));

describe('GlobalLinesEditor', () => {
  it('updates world summary and saves', async () => {
    render(<GlobalLinesEditor />);
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'World' } });
    const btn = screen.getByRole('button');
    fireEvent.click(btn);
    await waitFor(() => expect(mockUpdate).toHaveBeenCalled());
  });
});

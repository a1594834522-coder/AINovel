import { render, screen, fireEvent } from '@testing-library/react';
import OutlineView from '../../components/OutlineView';

const mockGenerate = jest.fn();

jest.mock('../../store/novelStore', () => ({
  useNovelStore: () => ({
    outline: { target_chapters: 2, chapters: [{ chapter_number: 1, title: 'A', summary: 'S' }] },
    generateOutline: mockGenerate,
    loading: false,
    error: undefined,
  }),
}));

describe('OutlineView', () => {
  it('renders outline and triggers generate', () => {
    render(<OutlineView />);
    const btn = screen.getByRole('button');
    fireEvent.click(btn);
    expect(mockGenerate).toHaveBeenCalled();
  });
});

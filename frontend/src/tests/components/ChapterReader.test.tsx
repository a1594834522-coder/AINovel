import { render, screen, fireEvent } from '@testing-library/react';
import ChapterReader from '../../components/ChapterReader';

const mockWrite = jest.fn();

jest.mock('../../store/novelStore', () => ({
  useNovelStore: () => ({
    chapters: [{ id: 'c1', chapter_number: 1, title: 'T', content: 'Content' }],
    writeNextChapter: mockWrite,
    loading: false,
    error: undefined,
  }),
}));

describe('ChapterReader', () => {
  it('renders and calls writeNextChapter', () => {
    render(<ChapterReader />);
    const btn = screen.getByRole('button');
    fireEvent.click(btn);
    expect(mockWrite).toHaveBeenCalled();
  });
});

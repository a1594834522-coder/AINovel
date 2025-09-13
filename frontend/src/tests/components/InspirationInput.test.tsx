import { render, screen, fireEvent } from '@testing-library/react';
import InspirationInput from '../../components/InspirationInput';

jest.mock('../../store/novelStore', () => {
  return {
    useNovelStore: () => ({
      createInspiration: jest.fn(),
      novelId: undefined,
      loading: false,
      error: undefined,
    }),
  };
});

describe('InspirationInput', () => {
  it('renders and submits', async () => {
    render(<InspirationInput />);
    const title = screen.getAllByRole('textbox')[0];
    fireEvent.change(title, { target: { value: '题目' } });
    const btn = screen.getByRole('button');
    fireEvent.click(btn);
    expect(btn).toBeInTheDocument();
  });
});

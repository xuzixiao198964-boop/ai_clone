import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import MemoryCard from '@/components/MemoryCard/MemoryCard';
import type { Memory } from '@/types';

describe('MemoryCard', () => {
  const mockMemory: Memory = {
    id: 42,
    memory_type: 'episodic',
    content: 'Had a great day at the park',
    importance: 8,
    source: 'manual',
    is_private: false,
    created_at: '2026-03-15T00:00:00Z',
  };

  const mockOnDelete = vi.fn();

  beforeEach(() => vi.clearAllMocks());

  it('renders memory type badge', () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    expect(screen.getByText('episodic')).toBeInTheDocument();
  });

  it('renders importance', () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    expect(screen.getByText('重要度: 8')).toBeInTheDocument();
  });

  it('renders content', () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    expect(screen.getByText('Had a great day at the park')).toBeInTheDocument();
  });

  it('renders source', () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    expect(screen.getByText('来源: manual')).toBeInTheDocument();
  });

  it('renders date', () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    const time = screen.getByRole('time');
    expect(time).toBeInTheDocument();
  });

  it('calls onDelete with memory id when delete button clicked', async () => {
    render(<MemoryCard memory={mockMemory} onDelete={mockOnDelete} />);
    const user = userEvent.setup();
    await user.click(screen.getByText('删除'));
    expect(mockOnDelete).toHaveBeenCalledWith(42);
  });
});

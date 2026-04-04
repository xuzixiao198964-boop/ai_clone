import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Memories from '@/pages/Memories/Memories';
import * as memoryApi from '@/api/memory';
import type { Memory } from '@/types';

vi.mock('@/api/memory', () => ({
  createMemory: vi.fn(),
  listMemories: vi.fn(),
  searchMemories: vi.fn(),
  deleteMemory: vi.fn(),
}));

const mockMemories: Memory[] = [
  { id: 1, memory_type: 'episodic', content: '去了公园', importance: 7, source: 'manual', is_private: false, created_at: '2026-01-01T00:00:00Z' },
  { id: 2, memory_type: 'semantic', content: '学了新技能', importance: 5, source: 'chat', is_private: false, created_at: '2026-01-02T00:00:00Z' },
];

describe('Memories', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(memoryApi.listMemories).mockResolvedValue(mockMemories);
  });

  it('loads memories on mount', async () => {
    render(<Memories />);
    await waitFor(() => {
      expect(memoryApi.listMemories).toHaveBeenCalled();
    });
    expect(screen.getByText('去了公园')).toBeInTheDocument();
    expect(screen.getByText('学了新技能')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    vi.mocked(memoryApi.listMemories).mockReturnValue(new Promise(() => {}));
    render(<Memories />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });

  it('shows empty state when no memories', async () => {
    vi.mocked(memoryApi.listMemories).mockResolvedValue([]);
    render(<Memories />);
    await waitFor(() => {
      expect(screen.getByText('暂无记忆')).toBeInTheDocument();
    });
  });

  it('creates a memory via the form', async () => {
    const newMemory: Memory = { id: 3, memory_type: 'episodic', content: '新记忆', importance: 5, source: 'manual', is_private: false, created_at: '' };
    vi.mocked(memoryApi.createMemory).mockResolvedValue(newMemory);
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('添加记忆')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), '新记忆');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(memoryApi.createMemory).toHaveBeenCalledWith({
        memory_type: 'episodic',
        content: '新记忆',
        importance: 5,
      });
    });
  });

  it('does not create when content is only whitespace', async () => {
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('内容')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), '   ');
    const form = screen.getByLabelText('内容').closest('form')!;
    fireEvent.submit(form);
    expect(memoryApi.createMemory).not.toHaveBeenCalled();
  });

  it('deletes a memory', async () => {
    vi.mocked(memoryApi.deleteMemory).mockResolvedValue(undefined);
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('去了公园')).toBeInTheDocument();
    });

    const deleteButtons = screen.getAllByText('删除');
    await user.click(deleteButtons[0]);

    await waitFor(() => {
      expect(memoryApi.deleteMemory).toHaveBeenCalledWith(1);
    });
  });

  it('searches memories', async () => {
    vi.mocked(memoryApi.searchMemories).mockResolvedValue([mockMemories[0]]);
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByPlaceholderText('搜索记忆...')).toBeInTheDocument();
    });

    await user.type(screen.getByPlaceholderText('搜索记忆...'), '公园');
    await user.click(screen.getByRole('button', { name: '搜索' }));

    await waitFor(() => {
      expect(memoryApi.searchMemories).toHaveBeenCalledWith('公园');
    });
  });

  it('loads all memories when search is empty', async () => {
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByPlaceholderText('搜索记忆...')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '搜索' }));

    expect(memoryApi.listMemories).toHaveBeenCalledTimes(2);
  });

  it('shows error when loading fails', async () => {
    vi.mocked(memoryApi.listMemories).mockRejectedValue(new Error('fail'));
    render(<Memories />);
    await waitFor(() => {
      expect(screen.getByText('加载记忆失败')).toBeInTheDocument();
    });
  });

  it('shows error when search fails', async () => {
    vi.mocked(memoryApi.searchMemories).mockRejectedValue(new Error('fail'));
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByPlaceholderText('搜索记忆...')).toBeInTheDocument();
    });

    await user.type(screen.getByPlaceholderText('搜索记忆...'), 'query');
    await user.click(screen.getByRole('button', { name: '搜索' }));

    await waitFor(() => {
      expect(screen.getByText('搜索失败')).toBeInTheDocument();
    });
  });

  it('shows error when create fails', async () => {
    vi.mocked(memoryApi.createMemory).mockRejectedValue(new Error('fail'));
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('内容')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), '新记忆');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('创建记忆失败')).toBeInTheDocument();
    });
  });

  it('shows error when delete fails', async () => {
    vi.mocked(memoryApi.deleteMemory).mockRejectedValue(new Error('fail'));
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('去了公园')).toBeInTheDocument();
    });

    const deleteButtons = screen.getAllByText('删除');
    await user.click(deleteButtons[0]);

    await waitFor(() => {
      expect(screen.getByText('删除记忆失败')).toBeInTheDocument();
    });
  });

  it('changes importance slider', async () => {
    render(<Memories />);
    await waitFor(() => {
      expect(screen.getByLabelText(/重要度/)).toBeInTheDocument();
    });
    fireEvent.change(screen.getByLabelText(/重要度/), { target: { value: '8' } });
    expect(screen.getByLabelText(/重要度.*8/)).toBeInTheDocument();
  });

  it('changes memory type via select', async () => {
    const newMemory: Memory = { id: 4, memory_type: 'semantic', content: 'test', importance: 5, source: '', is_private: false, created_at: '' };
    vi.mocked(memoryApi.createMemory).mockResolvedValue(newMemory);
    render(<Memories />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('类型')).toBeInTheDocument();
    });

    await user.selectOptions(screen.getByLabelText('类型'), 'semantic');
    await user.type(screen.getByLabelText('内容'), 'test');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(memoryApi.createMemory).toHaveBeenCalledWith(
        expect.objectContaining({ memory_type: 'semantic' }),
      );
    });
  });
});

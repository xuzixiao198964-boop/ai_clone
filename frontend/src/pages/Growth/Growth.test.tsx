import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Growth from '@/pages/Growth/Growth';
import * as growthApi from '@/api/growth';
import type { GrowthSnapshot, TimeCapsule } from '@/types';

vi.mock('@/api/growth', () => ({
  createSnapshot: vi.fn(),
  listSnapshots: vi.fn(),
  createCapsule: vi.fn(),
  listCapsules: vi.fn(),
}));

const mockSnapshots: GrowthSnapshot[] = [
  { id: 1, label: '2026春', personality_data: {}, memory_count: 10, knowledge_count: 5, created_at: '2026-04-01T00:00:00Z' },
];

const mockCapsules: TimeCapsule[] = [
  { id: 1, content: '未来的我你好', capsule_type: 'message', target_person: '自己', unlock_date: '2030-01-01', is_unlocked: false, created_at: '' },
];

describe('Growth', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(growthApi.listSnapshots).mockResolvedValue(mockSnapshots);
    vi.mocked(growthApi.listCapsules).mockResolvedValue(mockCapsules);
  });

  it('loads snapshots and capsules on mount', async () => {
    render(<Growth />);
    await waitFor(() => {
      expect(growthApi.listSnapshots).toHaveBeenCalled();
      expect(growthApi.listCapsules).toHaveBeenCalled();
    });
    expect(screen.getByText('2026春')).toBeInTheDocument();
    expect(screen.getByText('未来的我你好')).toBeInTheDocument();
    expect(screen.getByText('未解锁')).toBeInTheDocument();
  });

  it('shows empty state for snapshots', async () => {
    vi.mocked(growthApi.listSnapshots).mockResolvedValue([]);
    vi.mocked(growthApi.listCapsules).mockResolvedValue([]);
    render(<Growth />);
    await waitFor(() => {
      expect(screen.getByText('暂无快照')).toBeInTheDocument();
      expect(screen.getByText('暂无胶囊')).toBeInTheDocument();
    });
  });

  it('creates a snapshot', async () => {
    const newSnap: GrowthSnapshot = { id: 2, label: '2026夏', personality_data: {}, memory_count: 15, knowledge_count: 8, created_at: '' };
    vi.mocked(growthApi.createSnapshot).mockResolvedValue(newSnap);
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('标签')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('标签'), '2026夏');
    await user.click(screen.getByRole('button', { name: '创建快照' }));

    await waitFor(() => {
      expect(growthApi.createSnapshot).toHaveBeenCalledWith('2026夏');
    });
  });

  it('does not create snapshot with whitespace-only label', async () => {
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('标签')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('标签'), '   ');
    const form = screen.getByLabelText('标签').closest('form')!;
    fireEvent.submit(form);
    expect(growthApi.createSnapshot).not.toHaveBeenCalled();
  });

  it('creates a time capsule with all fields', async () => {
    const newCap: TimeCapsule = { id: 2, content: '新胶囊', capsule_type: 'letter', target_person: '未来自己', unlock_date: '2028-01-01', is_unlocked: false, created_at: '' };
    vi.mocked(growthApi.createCapsule).mockResolvedValue(newCap);
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('内容')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), '新胶囊');
    await user.selectOptions(screen.getByLabelText('类型'), 'letter');
    await user.type(screen.getByLabelText('目标人'), '未来自己');
    await user.type(screen.getByLabelText('解锁日期'), '2028-01-01');
    await user.click(screen.getByRole('button', { name: '创建胶囊' }));

    await waitFor(() => {
      expect(growthApi.createCapsule).toHaveBeenCalled();
    });
  });

  it('does not create capsule with whitespace-only content', async () => {
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('内容')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), '   ');
    await user.type(screen.getByLabelText('解锁日期'), '2028-01-01');
    const form = screen.getByLabelText('内容').closest('form')!;
    fireEvent.submit(form);
    expect(growthApi.createCapsule).not.toHaveBeenCalled();
  });

  it('shows error when loading fails', async () => {
    vi.mocked(growthApi.listSnapshots).mockRejectedValue(new Error('fail'));
    render(<Growth />);
    await waitFor(() => {
      expect(screen.getByText('加载失败')).toBeInTheDocument();
    });
  });

  it('shows error when creating snapshot fails', async () => {
    vi.mocked(growthApi.createSnapshot).mockRejectedValue(new Error('fail'));
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('标签')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('标签'), 'test');
    await user.click(screen.getByRole('button', { name: '创建快照' }));

    await waitFor(() => {
      expect(screen.getByText('创建快照失败')).toBeInTheDocument();
    });
  });

  it('shows error when creating capsule fails', async () => {
    vi.mocked(growthApi.createCapsule).mockRejectedValue(new Error('fail'));
    render(<Growth />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('内容')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('内容'), 'test');
    await user.type(screen.getByLabelText('解锁日期'), '2028-01-01');
    await user.click(screen.getByRole('button', { name: '创建胶囊' }));

    await waitFor(() => {
      expect(screen.getByText('创建时间胶囊失败')).toBeInTheDocument();
    });
  });

  it('shows unlocked status for unlocked capsules', async () => {
    vi.mocked(growthApi.listCapsules).mockResolvedValue([
      { ...mockCapsules[0], is_unlocked: true },
    ]);
    render(<Growth />);
    await waitFor(() => {
      expect(screen.getByText('已解锁')).toBeInTheDocument();
    });
  });

  it('truncates long capsule content', async () => {
    const longContent = 'a'.repeat(60);
    vi.mocked(growthApi.listCapsules).mockResolvedValue([
      { ...mockCapsules[0], content: longContent },
    ]);
    render(<Growth />);
    await waitFor(() => {
      expect(screen.getByText(longContent.substring(0, 50) + '...')).toBeInTheDocument();
    });
  });
});

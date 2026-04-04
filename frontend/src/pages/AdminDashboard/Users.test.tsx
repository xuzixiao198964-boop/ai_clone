import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Users from '@/pages/AdminDashboard/Users';
import * as adminApi from '@/api/admin';
import type { User } from '@/types';

vi.mock('@/api/admin', () => ({
  listUsers: vi.fn(),
  toggleUserStatus: vi.fn(),
}));

const mockUsers: User[] = [
  { id: 1, username: '13800000001', email: 'a@b.com', nickname: 'Alice', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '2026-01-01T00:00:00Z' },
  { id: 2, username: '13800000002', email: '', nickname: 'Bob', avatar: '', status: 'disabled', role: 'admin', onboarding_completed: true, created_at: '2026-01-02T00:00:00Z' },
];

describe('Users', () => {
  beforeEach(() => vi.clearAllMocks());

  it('loads and displays users', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue(mockUsers);
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });
    expect(screen.getByText('Bob')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    vi.mocked(adminApi.listUsers).mockReturnValue(new Promise(() => {}));
    render(<Users />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });

  it('shows error on failure', async () => {
    vi.mocked(adminApi.listUsers).mockRejectedValue(new Error('fail'));
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('加载用户列表失败')).toBeInTheDocument();
    });
  });

  it('filters users by search', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue(mockUsers);
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    await user.type(screen.getByPlaceholderText('搜索用户名、昵称或角色...'), 'Alice');

    expect(screen.getByText('Alice')).toBeInTheDocument();
    expect(screen.queryByText('Bob')).not.toBeInTheDocument();
  });

  it('toggles user status', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue(mockUsers);
    vi.mocked(adminApi.toggleUserStatus).mockResolvedValue({ ...mockUsers[0], status: 'disabled' });
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const disableBtn = screen.getByRole('button', { name: '禁用' });
    await user.click(disableBtn);

    expect(adminApi.toggleUserStatus).toHaveBeenCalledWith(1, 'disabled');
  });

  it('toggles disabled user back to active', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue(mockUsers);
    vi.mocked(adminApi.toggleUserStatus).mockResolvedValue({ ...mockUsers[1], status: 'active' });
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('Bob')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const enableBtn = screen.getByRole('button', { name: '启用' });
    await user.click(enableBtn);

    expect(adminApi.toggleUserStatus).toHaveBeenCalledWith(2, 'active');
  });

  it('shows toggle error', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue(mockUsers);
    vi.mocked(adminApi.toggleUserStatus).mockRejectedValue(new Error('fail'));
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    await user.click(screen.getByRole('button', { name: '禁用' }));

    await waitFor(() => {
      expect(screen.getByText('操作失败')).toBeInTheDocument();
    });
  });

  it('shows empty state', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue([]);
    render(<Users />);

    await waitFor(() => {
      expect(screen.getByText('暂无用户')).toBeInTheDocument();
    });
  });
});

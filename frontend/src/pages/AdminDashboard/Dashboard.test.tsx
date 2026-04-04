import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Dashboard from '@/pages/AdminDashboard/Dashboard';
import * as adminApi from '@/api/admin';

vi.mock('@/api/admin', () => ({
  listUsers: vi.fn(),
}));

describe('Dashboard', () => {
  beforeEach(() => vi.clearAllMocks());

  function renderDashboard() {
    return render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    );
  }

  it('renders title', () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue([]);
    renderDashboard();
    expect(screen.getByText('管理仪表盘')).toBeInTheDocument();
  });

  it('loads and displays stats', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue([
      { id: 1, username: '138', email: '', nickname: '', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
      { id: 2, username: '139', email: '', nickname: '', avatar: '', status: 'disabled', role: 'user', onboarding_completed: false, created_at: '' },
    ]);

    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText('2')).toBeInTheDocument();
    });
    expect(screen.getByText('用户总数')).toBeInTheDocument();
    expect(screen.getByText('活跃用户')).toBeInTheDocument();
  });

  it('shows error on failure', async () => {
    vi.mocked(adminApi.listUsers).mockRejectedValue(new Error('fail'));

    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText('加载统计数据失败')).toBeInTheDocument();
    });
  });

  it('renders quick links', async () => {
    vi.mocked(adminApi.listUsers).mockResolvedValue([]);
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText('用户管理')).toBeInTheDocument();
    });
    expect(screen.getByText('系统配置')).toBeInTheDocument();
    expect(screen.getByText('审计日志')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    vi.mocked(adminApi.listUsers).mockReturnValue(new Promise(() => {}));
    renderDashboard();
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });
});

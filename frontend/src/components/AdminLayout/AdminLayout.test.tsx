import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import AdminLayout from '@/components/AdminLayout/AdminLayout';
import { useAuth } from '@/store/auth';

const mockLogout = vi.fn();
const mockNavigate = vi.fn();

vi.mock('@/store/auth', () => ({
  useAuth: vi.fn(),
}));

vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('AdminLayout', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: mockLogout,
      register: vi.fn(),
      loadUser: vi.fn(),
    });
  });

  function renderLayout() {
    return render(
      <MemoryRouter initialEntries={['/admin']}>
        <AdminLayout />
      </MemoryRouter>,
    );
  }

  it('renders sidebar header', () => {
    renderLayout();
    expect(screen.getByText('AI Clone 管理后台')).toBeInTheDocument();
  });

  it('renders all admin nav items', () => {
    renderLayout();
    expect(screen.getByText('仪表盘')).toBeInTheDocument();
    expect(screen.getByText('用户管理')).toBeInTheDocument();
    expect(screen.getByText('系统配置')).toBeInTheDocument();
    expect(screen.getByText('审计日志')).toBeInTheDocument();
  });

  it('shows admin user info', () => {
    renderLayout();
    expect(screen.getByText('Admin')).toBeInTheDocument();
  });

  it('shows username when no nickname', () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: '', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: mockLogout,
      register: vi.fn(),
      loadUser: vi.fn(),
    });
    renderLayout();
    expect(screen.getByText('13800000000')).toBeInTheDocument();
  });

  it('logout button calls logout and navigates to /', async () => {
    renderLayout();
    const user = userEvent.setup();
    await user.click(screen.getByText('退出'));
    expect(mockLogout).toHaveBeenCalled();
    expect(mockNavigate).toHaveBeenCalledWith('/');
  });
});

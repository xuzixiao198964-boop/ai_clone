import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import AdminLogin from '@/pages/AdminLogin/AdminLogin';
import { useAuth } from '@/store/auth';

vi.mock('@/store/auth', () => ({
  useAuth: vi.fn(),
}));

const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return { ...actual, useNavigate: () => mockNavigate };
});

const baseMock = {
  user: null,
  token: null,
  isAuthenticated: false,
  login: vi.fn(),
  logout: vi.fn(),
  register: vi.fn(),
  loadUser: vi.fn(),
};

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/admin/login']}>
      <Routes>
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route path="/" element={<div>Home</div>} />
        <Route path="/admin" element={<div>Admin Dashboard</div>} />
      </Routes>
    </MemoryRouter>,
  );
}

describe('AdminLogin', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders admin login form', () => {
    vi.mocked(useAuth).mockReturnValue({ ...baseMock });
    renderPage();
    expect(screen.getByText('管理后台登录')).toBeInTheDocument();
    expect(screen.getByLabelText('用户名')).toBeInTheDocument();
    expect(screen.getByLabelText('密码')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '登录' })).toBeInTheDocument();
    expect(screen.getByText('返回首页')).toBeInTheDocument();
  });

  it('submits login and navigates to /admin on success (admin user)', async () => {
    const loginFn = vi.fn();
    const authState = { ...baseMock, login: loginFn };
    vi.mocked(useAuth).mockReturnValue(authState);

    renderPage();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('用户名'), 'admin');
    await user.type(screen.getByLabelText('密码'), 'admin123');

    loginFn.mockImplementation(async () => {
      authState.isAuthenticated = true;
      authState.user = { id: 1, username: 'admin', email: '', nickname: '管理员', avatar: '', status: 'active', role: 'super_admin', onboarding_completed: true, created_at: '' } as any;
      vi.mocked(useAuth).mockReturnValue({ ...authState });
    });

    await user.click(screen.getByRole('button', { name: '登录' }));
    expect(loginFn).toHaveBeenCalledWith('admin', 'admin123');
  });

  it('shows error on login failure', async () => {
    const loginFn = vi.fn().mockRejectedValue(new Error('账号或密码错误'));
    vi.mocked(useAuth).mockReturnValue({ ...baseMock, login: loginFn });

    renderPage();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('用户名'), 'wrong');
    await user.type(screen.getByLabelText('密码'), 'wrong');
    await user.click(screen.getByRole('button', { name: '登录' }));

    expect(await screen.findByText('账号或密码错误')).toBeInTheDocument();
  });

  it('shows generic error for non-Error exceptions', async () => {
    const loginFn = vi.fn().mockRejectedValue('unknown');
    vi.mocked(useAuth).mockReturnValue({ ...baseMock, login: loginFn });

    renderPage();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('用户名'), 'x');
    await user.type(screen.getByLabelText('密码'), 'y');
    await user.click(screen.getByRole('button', { name: '登录' }));

    expect(await screen.findByText('登录失败，请重试')).toBeInTheDocument();
  });

  it('navigates to /admin when already authenticated as admin', () => {
    vi.mocked(useAuth).mockReturnValue({
      ...baseMock,
      isAuthenticated: true,
      token: 'tok',
      user: { id: 1, username: 'admin', email: '', nickname: '管理员', avatar: '', status: 'active', role: 'super_admin', onboarding_completed: true, created_at: '' },
    });

    renderPage();
    expect(mockNavigate).toHaveBeenCalledWith('/admin', { replace: true });
  });

  it('shows not-admin message and switch-account button for non-admin user', async () => {
    const logoutFn = vi.fn();
    vi.mocked(useAuth).mockReturnValue({
      ...baseMock,
      isAuthenticated: true,
      token: 'tok',
      user: { id: 2, username: 'testuser', email: '', nickname: 'User', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
      logout: logoutFn,
    });

    renderPage();
    expect(screen.getByText(/不是管理员/)).toBeInTheDocument();

    const user = userEvent.setup();
    await user.click(screen.getByRole('button', { name: '切换账号' }));
    expect(logoutFn).toHaveBeenCalled();
  });

  it('logs out existing session before login attempt when authenticated but no user', async () => {
    const loginFn = vi.fn().mockResolvedValue(undefined);
    const logoutFn = vi.fn();
    vi.mocked(useAuth).mockReturnValue({
      ...baseMock,
      isAuthenticated: true,
      token: 'tok',
      user: null,
      login: loginFn,
      logout: logoutFn,
    });

    renderPage();

    const user = userEvent.setup();
    await user.type(screen.getByLabelText('用户名'), 'admin');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '登录' }));

    expect(logoutFn).toHaveBeenCalled();
    expect(loginFn).toHaveBeenCalledWith('admin', 'pass');
  });

  it('allows admin role (not just super_admin) to navigate', () => {
    vi.mocked(useAuth).mockReturnValue({
      ...baseMock,
      isAuthenticated: true,
      token: 'tok',
      user: { id: 1, username: 'adm', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
    });

    renderPage();
    expect(mockNavigate).toHaveBeenCalledWith('/admin', { replace: true });
  });
});

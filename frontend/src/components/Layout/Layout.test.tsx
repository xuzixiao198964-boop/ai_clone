import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import Layout from '@/components/Layout/Layout';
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

describe('Layout', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: 'TestUser', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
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
      <MemoryRouter>
        <Layout />
      </MemoryRouter>,
    );
  }

  it('renders sidebar header', () => {
    renderLayout();
    expect(screen.getByText('AI Clone')).toBeInTheDocument();
  });

  it('renders all navigation links', () => {
    renderLayout();
    expect(screen.getByText('对话')).toBeInTheDocument();
    expect(screen.getByText('记忆')).toBeInTheDocument();
    expect(screen.getByText('人格')).toBeInTheDocument();
    expect(screen.getByText('知识库')).toBeInTheDocument();
    expect(screen.getByText('情感')).toBeInTheDocument();
    expect(screen.getByText('成长')).toBeInTheDocument();
    expect(screen.getByText('伦理')).toBeInTheDocument();
    expect(screen.getByText('数据导入')).toBeInTheDocument();
    expect(screen.getByText('个人设置')).toBeInTheDocument();
  });

  it('does not show admin link for regular users', () => {
    renderLayout();
    expect(screen.queryByText('管理后台')).not.toBeInTheDocument();
  });

  it('shows admin link for admin users', () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: mockLogout,
      register: vi.fn(),
      loadUser: vi.fn(),
    });
    renderLayout();
    expect(screen.getByText('管理后台')).toBeInTheDocument();
  });

  it('applies active class to admin link when on /admin route', () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: mockLogout,
      register: vi.fn(),
      loadUser: vi.fn(),
    });
    render(
      <MemoryRouter initialEntries={['/admin']}>
        <Layout />
      </MemoryRouter>,
    );
    const adminLink = screen.getByText('管理后台');
    expect(adminLink.className).toContain('nav-link-active');
  });

  it('shows admin link for super_admin users', () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: 'Super', avatar: '', status: 'active', role: 'super_admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: mockLogout,
      register: vi.fn(),
      loadUser: vi.fn(),
    });
    renderLayout();
    expect(screen.getByText('管理后台')).toBeInTheDocument();
  });

  it('shows user nickname', () => {
    renderLayout();
    expect(screen.getByText('TestUser')).toBeInTheDocument();
  });

  it('shows user username when no nickname', () => {
    vi.mocked(useAuth).mockReturnValue({
      user: { id: 1, username: '13800000000', email: '', nickname: '', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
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

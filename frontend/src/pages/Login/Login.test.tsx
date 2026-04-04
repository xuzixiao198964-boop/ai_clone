import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import Login from '@/pages/Login/Login';
import { useAuth } from '@/store/auth';

const mockLogin = vi.fn();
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

describe('Login', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useAuth).mockReturnValue({
      user: null,
      token: null,
      isAuthenticated: false,
      login: mockLogin,
      logout: vi.fn(),
      register: vi.fn(),
      loadUser: vi.fn(),
    });
  });

  function renderLogin() {
    return render(
      <MemoryRouter initialEntries={['/app/login']}>
        <Login />
      </MemoryRouter>,
    );
  }

  it('renders login form', () => {
    renderLogin();
    expect(screen.getByText('登录 AI Clone')).toBeInTheDocument();
    expect(screen.getByLabelText('用户名')).toBeInTheDocument();
    expect(screen.getByLabelText('密码')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '登录' })).toBeInTheDocument();
  });

  it('has link to register page', () => {
    renderLogin();
    expect(screen.getByText('立即注册')).toHaveAttribute('href', '/app/register');
  });

  it('navigates to /app/chat when onboarding completed', async () => {
    mockLogin.mockResolvedValue({ id: 1, username: 'u', onboarding_completed: true });
    renderLogin();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), 'testuser');
    await user.type(screen.getByLabelText('密码'), 'password123');
    await user.click(screen.getByRole('button', { name: '登录' }));

    await waitFor(() => {
      expect(mockLogin).toHaveBeenCalledWith('testuser', 'password123');
    });
    expect(mockNavigate).toHaveBeenCalledWith('/app/chat');
  });

  it('navigates to /app/onboarding when onboarding not completed', async () => {
    mockLogin.mockResolvedValue({ id: 1, username: 'u', onboarding_completed: false });
    renderLogin();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), 'newuser');
    await user.type(screen.getByLabelText('密码'), 'password123');
    await user.click(screen.getByRole('button', { name: '登录' }));

    await waitFor(() => {
      expect(mockLogin).toHaveBeenCalledWith('newuser', 'password123');
    });
    expect(mockNavigate).toHaveBeenCalledWith('/app/onboarding');
  });

  it('shows error message on login failure', async () => {
    mockLogin.mockRejectedValue(new Error('凭证无效'));
    renderLogin();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'wrong');
    await user.click(screen.getByRole('button', { name: '登录' }));

    await waitFor(() => {
      expect(screen.getByText('凭证无效')).toBeInTheDocument();
    });
    expect(mockNavigate).not.toHaveBeenCalled();
  });

  it('shows generic error when error is not Error instance', async () => {
    mockLogin.mockRejectedValue('unknown');
    renderLogin();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'wrong');
    await user.click(screen.getByRole('button', { name: '登录' }));

    await waitFor(() => {
      expect(screen.getByText('登录失败，请重试')).toBeInTheDocument();
    });
  });

  it('shows loading state during login', async () => {
    let resolveLogin!: () => void;
    mockLogin.mockReturnValue(new Promise<void>((resolve) => { resolveLogin = resolve; }));
    renderLogin();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '登录' }));

    expect(screen.getByRole('button', { name: '登录中...' })).toBeDisabled();
    resolveLogin();
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '登录' })).not.toBeDisabled();
    });
  });
});

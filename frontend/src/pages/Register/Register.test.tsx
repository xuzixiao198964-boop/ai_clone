import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import Register from '@/pages/Register/Register';
import { useAuth } from '@/store/auth';

const mockRegister = vi.fn();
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

describe('Register', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useAuth).mockReturnValue({
      user: null,
      token: null,
      isAuthenticated: false,
      login: vi.fn(),
      logout: vi.fn(),
      register: mockRegister,
      loadUser: vi.fn(),
    });
  });

  function renderRegister() {
    return render(
      <MemoryRouter initialEntries={['/app/register']}>
        <Register />
      </MemoryRouter>,
    );
  }

  it('renders register form', () => {
    renderRegister();
    expect(screen.getByText('注册 AI Clone')).toBeInTheDocument();
    expect(screen.getByLabelText('用户名')).toBeInTheDocument();
    expect(screen.getByLabelText('密码')).toBeInTheDocument();
    expect(screen.getByLabelText('昵称（可选）')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '注册' })).toBeInTheDocument();
  });

  it('has link to login page', () => {
    renderRegister();
    expect(screen.getByText('去登录')).toHaveAttribute('href', '/app/login');
  });

  it('navigates to /app/onboarding for new user after register', async () => {
    mockRegister.mockResolvedValue({ id: 1, username: 'u', onboarding_completed: false });
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), 'newuser');
    await user.type(screen.getByLabelText('密码'), 'password123');
    await user.type(screen.getByLabelText('昵称（可选）'), 'MyNick');
    await user.click(screen.getByRole('button', { name: '注册' }));

    await waitFor(() => {
      expect(mockRegister).toHaveBeenCalledWith('newuser', 'password123', 'MyNick');
    });
    expect(mockNavigate).toHaveBeenCalledWith('/app/onboarding');
  });

  it('navigates to /app/chat for returning user after register', async () => {
    mockRegister.mockResolvedValue({ id: 2, username: 'x', onboarding_completed: true });
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), 'existuser');
    await user.type(screen.getByLabelText('密码'), 'password123');
    await user.click(screen.getByRole('button', { name: '注册' }));

    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/app/chat');
    });
  });

  it('passes undefined nickname when empty', async () => {
    mockRegister.mockResolvedValue({ id: 1, username: 'u', onboarding_completed: false });
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '注册' }));

    await waitFor(() => {
      expect(mockRegister).toHaveBeenCalledWith('13800000000', 'pass', undefined);
    });
  });

  it('shows error message on failure', async () => {
    mockRegister.mockRejectedValue(new Error('用户名已注册'));
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '注册' }));

    await waitFor(() => {
      expect(screen.getByText('用户名已注册')).toBeInTheDocument();
    });
  });

  it('shows generic error when error is not Error instance', async () => {
    mockRegister.mockRejectedValue('unknown');
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '注册' }));

    await waitFor(() => {
      expect(screen.getByText('注册失败，请重试')).toBeInTheDocument();
    });
  });

  it('shows loading state during registration', async () => {
    let resolveReg!: () => void;
    mockRegister.mockReturnValue(new Promise<void>((resolve) => { resolveReg = resolve; }));
    renderRegister();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('用户名'), '13800000000');
    await user.type(screen.getByLabelText('密码'), 'pass');
    await user.click(screen.getByRole('button', { name: '注册' }));

    expect(screen.getByRole('button', { name: '注册中...' })).toBeDisabled();
    resolveReg();
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '注册' })).not.toBeDisabled();
    });
  });
});

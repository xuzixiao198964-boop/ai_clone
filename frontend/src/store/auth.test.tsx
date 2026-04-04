import { render, screen, act, waitFor } from '@testing-library/react';
import { AuthProvider, useAuth } from '@/store/auth';
import * as authApi from '@/api/auth';
import * as userApi from '@/api/user';
import * as storage from '@/utils/storage';

vi.mock('@/api/auth', () => ({
  register: vi.fn(),
  login: vi.fn(),
  refreshToken: vi.fn(),
}));

vi.mock('@/api/user', () => ({
  getProfile: vi.fn(),
  updateProfile: vi.fn(),
  changePassword: vi.fn(),
}));

vi.mock('@/utils/storage', () => ({
  getToken: vi.fn(() => null),
  setToken: vi.fn(),
  removeToken: vi.fn(),
  getRefreshToken: vi.fn(() => null),
  setRefreshToken: vi.fn(),
  removeRefreshToken: vi.fn(),
}));

const mockUser = {
  id: 1,
  username: 'testuser',
  email: 'test@test.com',
  nickname: 'Test',
  avatar: '',
  status: 'active',
  role: 'user',
  onboarding_completed: false,
  created_at: '2026-01-01',
};

function TestConsumer() {
  const auth = useAuth();
  return (
    <div>
      <span data-testid="authenticated">{String(auth.isAuthenticated)}</span>
      <span data-testid="user">{auth.user?.nickname || 'null'}</span>
      <span data-testid="token">{auth.token || 'null'}</span>
      <button data-testid="login" onClick={() => auth.login('testuser', 'pass')}>Login</button>
      <button data-testid="logout" onClick={() => auth.logout()}>Logout</button>
      <button data-testid="register" onClick={() => auth.register('testuser', 'pass', 'Nick')}>Register</button>
      <button data-testid="loadUser" onClick={() => auth.loadUser()}>LoadUser</button>
    </div>
  );
}

describe('AuthProvider & useAuth', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(storage.getToken).mockReturnValue(null);
  });

  it('throws when useAuth is used outside AuthProvider', () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(() => render(<TestConsumer />)).toThrow('useAuth must be used within AuthProvider');
    spy.mockRestore();
  });

  it('starts with unauthenticated state when no token', () => {
    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(screen.getByTestId('user')).toHaveTextContent('null');
    expect(screen.getByTestId('token')).toHaveTextContent('null');
  });

  it('loads user on mount when token exists', async () => {
    vi.mocked(storage.getToken).mockReturnValue('existing-token');
    vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    expect(screen.getByTestId('token')).toHaveTextContent('existing-token');
    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('Test');
    });
    expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
  });

  it('clears state when loadUser fails on mount', async () => {
    vi.mocked(storage.getToken).mockReturnValue('bad-token');
    vi.mocked(userApi.getProfile).mockRejectedValue(new Error('401'));

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => {
      expect(storage.removeToken).toHaveBeenCalled();
    });
    expect(storage.removeRefreshToken).toHaveBeenCalled();
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
  });

  it('login calls API, stores tokens, loads profile', async () => {
    vi.mocked(authApi.login).mockResolvedValue({
      access_token: 'new-at',
      refresh_token: 'new-rt',
      token_type: 'bearer',
    });
    vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await act(async () => {
      screen.getByTestId('login').click();
    });

    expect(authApi.login).toHaveBeenCalledWith('testuser', 'pass');
    expect(storage.setToken).toHaveBeenCalledWith('new-at');
    expect(storage.setRefreshToken).toHaveBeenCalledWith('new-rt');
    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('Test');
    });
  });

  it('register calls register then login', async () => {
    vi.mocked(authApi.register).mockResolvedValue(mockUser);
    vi.mocked(authApi.login).mockResolvedValue({
      access_token: 'reg-at',
      refresh_token: 'reg-rt',
      token_type: 'bearer',
    });
    vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await act(async () => {
      screen.getByTestId('register').click();
    });

    expect(authApi.register).toHaveBeenCalledWith('testuser', 'pass', 'Nick');
    expect(authApi.login).toHaveBeenCalledWith('testuser', 'pass');
  });

  it('logout clears tokens and user state', async () => {
    vi.mocked(storage.getToken).mockReturnValue('token');
    vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('true');
    });

    await act(async () => {
      screen.getByTestId('logout').click();
    });

    expect(storage.removeToken).toHaveBeenCalled();
    expect(storage.removeRefreshToken).toHaveBeenCalled();
    expect(screen.getByTestId('authenticated')).toHaveTextContent('false');
    expect(screen.getByTestId('user')).toHaveTextContent('null');
  });

  it('loadUser refreshes profile data', async () => {
    vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await act(async () => {
      screen.getByTestId('loadUser').click();
    });

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('Test');
    });
  });
});

import { render, screen } from '@testing-library/react';
import App from '@/App';
import { useAuth } from '@/store/auth';

vi.mock('@/store/auth', () => ({
  AuthProvider: ({ children }: { children: React.ReactNode }) => <>{children}</>,
  useAuth: vi.fn(),
}));

vi.mock('@/components/WebsiteLayout/WebsiteLayout', () => {
  const { Outlet } = require('react-router-dom');
  return { default: () => <div data-testid="website-layout"><Outlet /></div> };
});

vi.mock('@/components/AdminLayout/AdminLayout', () => {
  const { Outlet } = require('react-router-dom');
  return { default: () => <div data-testid="admin-layout"><Outlet /></div> };
});

vi.mock('@/pages/Login/Login', () => ({
  default: () => <div data-testid="login-page">Login Page</div>,
}));

vi.mock('@/pages/Register/Register', () => ({
  default: () => <div data-testid="register-page">Register Page</div>,
}));

vi.mock('@/pages/Website/Home', () => ({
  default: () => <div data-testid="home-page">Home Page</div>,
}));

vi.mock('@/pages/Website/Features', () => ({
  default: () => <div data-testid="features-page">Features Page</div>,
}));

vi.mock('@/pages/Website/About', () => ({
  default: () => <div data-testid="about-page">About Page</div>,
}));

vi.mock('@/pages/Chat/Chat', () => ({
  default: () => <div data-testid="chat-page">Chat Page</div>,
}));

vi.mock('@/pages/Memories/Memories', () => ({
  default: () => <div data-testid="memories-page">Memories Page</div>,
}));

vi.mock('@/pages/Profile/Profile', () => ({
  default: () => <div data-testid="profile-page">Profile Page</div>,
}));

vi.mock('@/pages/Personality/Personality', () => ({
  default: () => <div data-testid="personality-page">Personality Page</div>,
}));

vi.mock('@/pages/Knowledge/Knowledge', () => ({
  default: () => <div data-testid="knowledge-page">Knowledge Page</div>,
}));

vi.mock('@/pages/Emotions/Emotions', () => ({
  default: () => <div data-testid="emotions-page">Emotions Page</div>,
}));

vi.mock('@/pages/Growth/Growth', () => ({
  default: () => <div data-testid="growth-page">Growth Page</div>,
}));

vi.mock('@/pages/Ethics/Ethics', () => ({
  default: () => <div data-testid="ethics-page">Ethics Page</div>,
}));

vi.mock('@/pages/DataImport/DataImport', () => ({
  default: () => <div data-testid="data-page">Data Page</div>,
}));

vi.mock('@/pages/Onboarding/Onboarding', () => ({
  default: () => <div data-testid="onboarding-page">Onboarding Page</div>,
}));

vi.mock('@/pages/AdminDashboard/Dashboard', () => ({
  default: () => <div data-testid="admin-dashboard">Admin Dashboard</div>,
}));

vi.mock('@/pages/AdminDashboard/Users', () => ({
  default: () => <div data-testid="admin-users">Admin Users</div>,
}));

vi.mock('@/pages/AdminDashboard/SystemSettings', () => ({
  default: () => <div data-testid="admin-settings">Admin Settings</div>,
}));

vi.mock('@/pages/AdminDashboard/AuditLogs', () => ({
  default: () => <div data-testid="admin-auditlogs">Admin AuditLogs</div>,
}));

function mockAuth(overrides: Partial<ReturnType<typeof useAuth>> = {}) {
  vi.mocked(useAuth).mockReturnValue({
    user: null,
    token: null,
    isAuthenticated: false,
    login: vi.fn(),
    logout: vi.fn(),
    register: vi.fn(),
    loadUser: vi.fn(),
    ...overrides,
  });
}

describe('App', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders home page at /', () => {
    mockAuth();
    window.history.pushState({}, '', '/');
    render(<App />);
    expect(screen.getByTestId('home-page')).toBeInTheDocument();
  });

  it('renders features page at /features', () => {
    mockAuth();
    window.history.pushState({}, '', '/features');
    render(<App />);
    expect(screen.getByTestId('features-page')).toBeInTheDocument();
  });

  it('renders about page at /about', () => {
    mockAuth();
    window.history.pushState({}, '', '/about');
    render(<App />);
    expect(screen.getByTestId('about-page')).toBeInTheDocument();
  });

  it('renders login page at /app/login', () => {
    mockAuth();
    window.history.pushState({}, '', '/app/login');
    render(<App />);
    expect(screen.getByTestId('login-page')).toBeInTheDocument();
  });

  it('renders register page at /app/register', () => {
    mockAuth();
    window.history.pushState({}, '', '/app/register');
    render(<App />);
    expect(screen.getByTestId('register-page')).toBeInTheDocument();
  });

  it('redirects to /app/login for protected routes when not authenticated', () => {
    mockAuth({ token: null });
    window.history.pushState({}, '', '/app/chat');
    render(<App />);
    expect(screen.getByTestId('login-page')).toBeInTheDocument();
  });

  it('shows loading for protected routes when token exists but not authenticated', () => {
    mockAuth({ token: 'some-token', isAuthenticated: false });
    window.history.pushState({}, '', '/app/chat');
    render(<App />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });

  it('redirects /app to /app/login', () => {
    mockAuth();
    window.history.pushState({}, '', '/app');
    render(<App />);
    expect(screen.getByTestId('login-page')).toBeInTheDocument();
  });

  it('renders onboarding page when authenticated', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Test', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
      token: 'token',
      isAuthenticated: true,
    });
    window.history.pushState({}, '', '/app/onboarding');
    render(<App />);
    expect(screen.getByTestId('onboarding-page')).toBeInTheDocument();
  });

  it('renders chat page when authenticated', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Test', avatar: '', status: 'active', role: 'user', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
    });
    window.history.pushState({}, '', '/app/chat');
    render(<App />);
    expect(screen.getByTestId('chat-page')).toBeInTheDocument();
  });

  it('renders memories page when authenticated', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Test', avatar: '', status: 'active', role: 'user', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
    });
    window.history.pushState({}, '', '/app/memories');
    render(<App />);
    expect(screen.getByTestId('memories-page')).toBeInTheDocument();
  });

  it('redirects unknown routes to /', () => {
    mockAuth();
    window.history.pushState({}, '', '/unknown');
    render(<App />);
    expect(screen.getByTestId('home-page')).toBeInTheDocument();
  });

  it('renders admin dashboard when authenticated', () => {
    mockAuth({
      user: { id: 1, username: 'adminuser', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'token',
      isAuthenticated: true,
    });
    window.history.pushState({}, '', '/admin');
    render(<App />);
    expect(screen.getByTestId('admin-dashboard')).toBeInTheDocument();
  });
});

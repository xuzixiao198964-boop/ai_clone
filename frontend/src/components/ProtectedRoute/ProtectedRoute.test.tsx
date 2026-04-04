import { render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import ProtectedRoute from '@/components/ProtectedRoute/ProtectedRoute';
import { useAuth } from '@/store/auth';

vi.mock('@/store/auth', () => ({
  useAuth: vi.fn(),
}));

function renderWithRouter(
  ui: React.ReactNode,
  initialEntries = ['/protected'],
  requiredRole?: 'admin',
) {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <Routes>
        <Route path="/app/login" element={<div>App Login Page</div>} />
        <Route path="/admin/login" element={<div>Admin Login Page</div>} />
        <Route path="/" element={<div>Home Page</div>} />
        <Route
          path="/protected"
          element={
            <ProtectedRoute requiredRole={requiredRole}>{ui}</ProtectedRoute>
          }
        />
      </Routes>
    </MemoryRouter>,
  );
}

const mockAuth = (overrides: Partial<ReturnType<typeof useAuth>> = {}) => {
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
};

describe('ProtectedRoute', () => {
  it('redirects to /app/login when no token (normal route)', () => {
    mockAuth();
    renderWithRouter(<div>Protected Content</div>);
    expect(screen.getByText('App Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('redirects to /admin/login when no token (admin route)', () => {
    mockAuth();
    renderWithRouter(<div>Admin Content</div>, ['/protected'], 'admin');
    expect(screen.getByText('Admin Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Admin Content')).not.toBeInTheDocument();
  });

  it('shows loading when token exists but not authenticated', () => {
    mockAuth({ token: 'some-token' });
    renderWithRouter(<div>Protected Content</div>);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('renders children when authenticated', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Test', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
      token: 'valid-token',
      isAuthenticated: true,
    });
    renderWithRouter(<div>Protected Content</div>);
    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });

  it('redirects non-admin user to /admin/login on admin route', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Test', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '' },
      token: 'valid-token',
      isAuthenticated: true,
    });
    renderWithRouter(<div>Admin Content</div>, ['/protected'], 'admin');
    expect(screen.getByText('Admin Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Admin Content')).not.toBeInTheDocument();
  });

  it('allows admin user on admin route', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Admin', avatar: '', status: 'active', role: 'admin', onboarding_completed: true, created_at: '' },
      token: 'valid-token',
      isAuthenticated: true,
    });
    renderWithRouter(<div>Admin Content</div>, ['/protected'], 'admin');
    expect(screen.getByText('Admin Content')).toBeInTheDocument();
  });

  it('allows super_admin user on admin route', () => {
    mockAuth({
      user: { id: 1, username: 'testuser', email: '', nickname: 'Super', avatar: '', status: 'active', role: 'super_admin', onboarding_completed: true, created_at: '' },
      token: 'valid-token',
      isAuthenticated: true,
    });
    renderWithRouter(<div>Admin Content</div>, ['/protected'], 'admin');
    expect(screen.getByText('Admin Content')).toBeInTheDocument();
  });
});

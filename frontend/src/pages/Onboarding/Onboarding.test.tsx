import { render, screen, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import Onboarding from '@/pages/Onboarding/Onboarding';
import { useAuth } from '@/store/auth';
import * as userApi from '@/api/user';

const mockNavigate = vi.fn();
const mockLoadUser = vi.fn();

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

vi.mock('@/api/user', () => ({
  getProfile: vi.fn(),
  updateProfile: vi.fn(),
  changePassword: vi.fn(),
  completeOnboarding: vi.fn(),
}));

function mockAuth(overrides: Partial<ReturnType<typeof useAuth>> = {}) {
  vi.mocked(useAuth).mockReturnValue({
    user: {
      id: 1, username: 'test', email: '', nickname: 'Tester',
      avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '',
    },
    token: 'tok',
    isAuthenticated: true,
    login: vi.fn(),
    logout: vi.fn(),
    register: vi.fn(),
    loadUser: mockLoadUser,
    ...overrides,
  });
}

function renderOnboarding() {
  return render(
    <MemoryRouter initialEntries={['/app/onboarding']}>
      <Onboarding />
    </MemoryRouter>,
  );
}

describe('Onboarding', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.useFakeTimers({ shouldAdvanceTime: true });
    Element.prototype.scrollIntoView = vi.fn();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('redirects to /app/chat if onboarding already completed', () => {
    mockAuth({
      user: {
        id: 1, username: 'test', email: '', nickname: 'Tester',
        avatar: '', status: 'active', role: 'user', onboarding_completed: true, created_at: '',
      },
    });
    renderOnboarding();
    expect(mockNavigate).toHaveBeenCalledWith('/app/chat', { replace: true });
  });

  it('shows welcome messages with nickname', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(2000); });

    expect(screen.getByText(/你好，Tester！欢迎来到 AI Clone/)).toBeInTheDocument();
    expect(screen.getByText(/数字分身助手/)).toBeInTheDocument();
    expect(screen.getByText(/引导 1 \/ 7/)).toBeInTheDocument();
  });

  it('shows welcome messages without nickname', async () => {
    mockAuth({
      user: {
        id: 1, username: 'test', email: '', nickname: '',
        avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '',
      },
    });
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(2000); });

    expect(screen.getByText(/你好！欢迎来到 AI Clone/)).toBeInTheDocument();
  });

  it('shows personality test step with highlight and action buttons', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    expect(screen.getByText(/强烈建议你完成「人格测试」/)).toBeInTheDocument();
    expect(screen.getByText(/强烈推荐完成此步骤/)).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '去做人格测试' })).toBeInTheDocument();
    });
    expect(screen.getByRole('button', { name: '稍后再说' })).toBeInTheDocument();
  });

  it('navigates to personality page when clicking action button', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '去做人格测试' })).toBeInTheDocument();
    });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    await user.click(screen.getByRole('button', { name: '去做人格测试' }));
    expect(mockNavigate).toHaveBeenCalledWith('/app/personality');
  });

  it('shows warning when skipping personality test', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '稍后再说' })).toBeInTheDocument();
    });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    await user.click(screen.getByRole('button', { name: '稍后再说' }));

    await act(async () => { vi.advanceTimersByTime(3000); });

    expect(screen.getByText(/人格测试对数字分身的质量影响很大/)).toBeInTheDocument();
  });

  it('progresses through steps when skipping', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });

    // Skip personality (step 0)
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '稍后再说' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '稍后再说' }));
    await act(async () => { vi.advanceTimersByTime(5000); });

    // Skip memory (step 1)
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '跳过' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '跳过' }));
    await act(async () => { vi.advanceTimersByTime(5000); });

    expect(screen.getByText(/引导 3 \/ 7/)).toBeInTheDocument();
  });

  it('shows completion message after all steps and calls completeOnboarding', async () => {
    mockAuth();
    vi.mocked(userApi.completeOnboarding).mockResolvedValue(undefined);
    mockLoadUser.mockResolvedValue(undefined);
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });

    const skipLabels = ['稍后再说', '跳过', '跳过', '跳过', '跳过', '跳过', '跳过'];
    for (const label of skipLabels) {
      await waitFor(() => {
        expect(screen.getByRole('button', { name: label })).toBeInTheDocument();
      });
      await user.click(screen.getByRole('button', { name: label }));
      await act(async () => { vi.advanceTimersByTime(5000); });
    }

    await waitFor(() => {
      expect(screen.getByText(/引导已全部完成/)).toBeInTheDocument();
    });

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '开始对话' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '开始对话' }));

    await waitFor(() => {
      expect(userApi.completeOnboarding).toHaveBeenCalled();
    });
    expect(mockNavigate).toHaveBeenCalledWith('/app/chat', { replace: true });
  });

  it('skip all button calls completeOnboarding and navigates to chat', async () => {
    mockAuth();
    vi.mocked(userApi.completeOnboarding).mockResolvedValue(undefined);
    mockLoadUser.mockResolvedValue(undefined);
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(1000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    const skipAllBtn = screen.getByRole('button', { name: '跳过引导' });
    expect(skipAllBtn).toBeInTheDocument();
    await user.click(skipAllBtn);

    await waitFor(() => {
      expect(userApi.completeOnboarding).toHaveBeenCalled();
      expect(mockNavigate).toHaveBeenCalledWith('/app/chat', { replace: true });
    });
  });

  it('handles completeOnboarding error gracefully on skip all', async () => {
    mockAuth();
    vi.mocked(userApi.completeOnboarding).mockRejectedValue(new Error('fail'));
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(1000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    await user.click(screen.getByRole('button', { name: '跳过引导' }));

    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/app/chat', { replace: true });
    });
  });

  it('handles completeOnboarding error gracefully on finish', async () => {
    mockAuth();
    vi.mocked(userApi.completeOnboarding).mockRejectedValue(new Error('fail'));
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });

    const skipLabels = ['稍后再说', '跳过', '跳过', '跳过', '跳过', '跳过', '跳过'];
    for (const label of skipLabels) {
      await waitFor(() => {
        expect(screen.getByRole('button', { name: label })).toBeInTheDocument();
      });
      await user.click(screen.getByRole('button', { name: label }));
      await act(async () => { vi.advanceTimersByTime(5000); });
    }

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '开始对话' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '开始对话' }));

    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/app/chat', { replace: true });
    });
  });

  it('shows step-specific action labels for non-personality steps', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });

    // Skip personality
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '稍后再说' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '稍后再说' }));
    await act(async () => { vi.advanceTimersByTime(5000); });

    // Memory step should show "添加记忆"
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '添加记忆' })).toBeInTheDocument();
    });
  });

  it('navigates to correct route for non-personality action', async () => {
    mockAuth();
    renderOnboarding();

    await act(async () => { vi.advanceTimersByTime(5000); });

    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });

    // Skip personality
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '稍后再说' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '稍后再说' }));
    await act(async () => { vi.advanceTimersByTime(5000); });

    // Click memory action
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '添加记忆' })).toBeInTheDocument();
    });
    await user.click(screen.getByRole('button', { name: '添加记忆' }));
    expect(mockNavigate).toHaveBeenCalledWith('/app/memories');
  });
});

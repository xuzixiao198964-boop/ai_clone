import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Profile from '@/pages/Profile/Profile';
import * as userApi from '@/api/user';
import { useAuth } from '@/store/auth';
import type { User } from '@/types';

vi.mock('@/api/user', () => ({
  getProfile: vi.fn(),
  updateProfile: vi.fn(),
  changePassword: vi.fn(),
}));

const mockLoadUser = vi.fn();

vi.mock('@/store/auth', () => ({
  useAuth: vi.fn(),
}));

const mockProfile: User = {
  id: 1,
  username: '13800000000',
  email: 'test@test.com',
  nickname: 'TestUser',
  avatar: '',
  status: 'active',
  role: 'user',
  onboarding_completed: false,
  created_at: '2026-01-01T00:00:00Z',
};

describe('Profile', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useAuth).mockReturnValue({
      user: mockProfile,
      token: 'token',
      isAuthenticated: true,
      login: vi.fn(),
      logout: vi.fn(),
      register: vi.fn(),
      loadUser: mockLoadUser,
    });
    vi.mocked(userApi.getProfile).mockResolvedValue(mockProfile);
  });

  it('loads profile on mount and displays info', async () => {
    render(<Profile />);
    await waitFor(() => {
      expect(userApi.getProfile).toHaveBeenCalled();
    });
    expect(screen.getByText('用户名: 13800000000')).toBeInTheDocument();
    expect(screen.getByText('角色: user')).toBeInTheDocument();
  });

  it('populates edit form with profile data', async () => {
    render(<Profile />);
    await waitFor(() => {
      expect((screen.getByLabelText('昵称') as HTMLInputElement).value).toBe('TestUser');
    });
    expect((screen.getByLabelText('邮箱') as HTMLInputElement).value).toBe('test@test.com');
  });

  it('updates profile on form submit', async () => {
    const updated = { ...mockProfile, nickname: 'NewName', email: 'new@test.com' };
    vi.mocked(userApi.updateProfile).mockResolvedValue(updated);
    render(<Profile />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect((screen.getByLabelText('昵称') as HTMLInputElement).value).toBe('TestUser');
    });

    await user.clear(screen.getByLabelText('昵称'));
    await user.type(screen.getByLabelText('昵称'), 'NewName');
    await user.clear(screen.getByLabelText('邮箱'));
    await user.type(screen.getByLabelText('邮箱'), 'new@test.com');
    await user.click(screen.getByRole('button', { name: '保存' }));

    await waitFor(() => {
      expect(userApi.updateProfile).toHaveBeenCalledWith({ nickname: 'NewName', email: 'new@test.com' });
    });
    expect(mockLoadUser).toHaveBeenCalled();
    expect(screen.getByText('更新成功')).toBeInTheDocument();
  });

  it('shows error when profile update fails', async () => {
    vi.mocked(userApi.updateProfile).mockRejectedValue(new Error('fail'));
    render(<Profile />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('昵称')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '保存' }));

    await waitFor(() => {
      expect(screen.getByText('更新失败')).toBeInTheDocument();
    });
  });

  it('changes password successfully', async () => {
    vi.mocked(userApi.changePassword).mockResolvedValue(undefined);
    render(<Profile />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('当前密码')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('当前密码'), 'oldpass');
    await user.type(screen.getByLabelText('新密码'), 'newpass');
    await user.click(screen.getByRole('button', { name: '修改密码' }));

    await waitFor(() => {
      expect(userApi.changePassword).toHaveBeenCalledWith('oldpass', 'newpass');
    });
    expect(screen.getByText('密码修改成功')).toBeInTheDocument();
  });

  it('shows error when password change fails', async () => {
    vi.mocked(userApi.changePassword).mockRejectedValue(new Error('fail'));
    render(<Profile />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('当前密码')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('当前密码'), 'oldpass');
    await user.type(screen.getByLabelText('新密码'), 'newpass');
    await user.click(screen.getByRole('button', { name: '修改密码' }));

    await waitFor(() => {
      expect(screen.getByText('密码修改失败')).toBeInTheDocument();
    });
  });

  it('shows error when loading profile fails', async () => {
    vi.mocked(userApi.getProfile).mockRejectedValue(new Error('fail'));
    render(<Profile />);
    await waitFor(() => {
      expect(screen.getByText('加载个人信息失败')).toBeInTheDocument();
    });
  });

  it('handles profile with empty nickname and email', async () => {
    vi.mocked(userApi.getProfile).mockResolvedValue({
      ...mockProfile,
      nickname: '',
      email: '',
    });
    render(<Profile />);
    await waitFor(() => {
      expect((screen.getByLabelText('昵称') as HTMLInputElement).value).toBe('');
    });
    expect((screen.getByLabelText('邮箱') as HTMLInputElement).value).toBe('');
  });
});

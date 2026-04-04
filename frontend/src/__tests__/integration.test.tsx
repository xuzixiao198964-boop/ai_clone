import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from '@/store/auth';
import Login from '@/pages/Login/Login';
import Register from '@/pages/Register/Register';
import Chat from '@/pages/Chat/Chat';
import Memories from '@/pages/Memories/Memories';
import * as authApi from '@/api/auth';
import * as userApi from '@/api/user';
import * as chatApi from '@/api/chat';
import * as memoryApi from '@/api/memory';
import * as storage from '@/utils/storage';
import type { User, Conversation, Message, Memory } from '@/types';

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

vi.mock('@/api/chat', () => ({
  createConversation: vi.fn(),
  listConversations: vi.fn(),
  sendMessage: vi.fn(),
  getMessages: vi.fn(),
}));

vi.mock('@/api/memory', () => ({
  createMemory: vi.fn(),
  listMemories: vi.fn(),
  searchMemories: vi.fn(),
  deleteMemory: vi.fn(),
}));

vi.mock('@/utils/storage', () => ({
  getToken: vi.fn(() => null),
  setToken: vi.fn(),
  removeToken: vi.fn(),
  getRefreshToken: vi.fn(() => null),
  setRefreshToken: vi.fn(),
  removeRefreshToken: vi.fn(),
}));

const mockUser: User = {
  id: 1, username: '13800000000', email: '', nickname: 'TestUser', avatar: '', status: 'active', role: 'user', onboarding_completed: false, created_at: '',
};

describe('Integration Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(storage.getToken).mockReturnValue(null);
  });

  describe('Login Flow', () => {
    it('fills form, submits, and navigates to onboarding when not completed', async () => {
      vi.mocked(authApi.login).mockResolvedValue({
        access_token: 'at', refresh_token: 'rt', token_type: 'bearer',
      });
      vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);
      vi.mocked(chatApi.listConversations).mockResolvedValue([]);

      let currentPath = '/app/login';
      function LocationTracker() {
        const { useLocation } = require('react-router-dom');
        const loc = useLocation();
        currentPath = loc.pathname;
        return null;
      }

      render(
        <MemoryRouter initialEntries={['/app/login']}>
          <AuthProvider>
            <LocationTracker />
            <Routes>
              <Route path="/app/login" element={<Login />} />
              <Route path="/app/onboarding" element={<div data-testid="onboarding-destination">Onboarding</div>} />
              <Route path="/app/chat" element={<div data-testid="chat-destination">Chat</div>} />
            </Routes>
          </AuthProvider>
        </MemoryRouter>,
      );

      const user = userEvent.setup();
      await user.type(screen.getByLabelText('用户名'), '13800000000');
      await user.type(screen.getByLabelText('密码'), 'password');
      await user.click(screen.getByRole('button', { name: '登录' }));

      await waitFor(() => {
        expect(currentPath).toBe('/app/onboarding');
      });
    });
  });

  describe('Register Flow', () => {
    it('fills form, submits, and navigates to onboarding when not completed', async () => {
      vi.mocked(authApi.register).mockResolvedValue(mockUser);
      vi.mocked(authApi.login).mockResolvedValue({
        access_token: 'at', refresh_token: 'rt', token_type: 'bearer',
      });
      vi.mocked(userApi.getProfile).mockResolvedValue(mockUser);

      let currentPath = '/app/register';
      function LocationTracker() {
        const { useLocation } = require('react-router-dom');
        const loc = useLocation();
        currentPath = loc.pathname;
        return null;
      }

      render(
        <MemoryRouter initialEntries={['/app/register']}>
          <AuthProvider>
            <LocationTracker />
            <Routes>
              <Route path="/app/register" element={<Register />} />
              <Route path="/app/onboarding" element={<div data-testid="onboarding-destination">Onboarding</div>} />
              <Route path="/app/chat" element={<div data-testid="chat-destination">Chat</div>} />
            </Routes>
          </AuthProvider>
        </MemoryRouter>,
      );

      const user = userEvent.setup();
      await user.type(screen.getByLabelText('用户名'), '13800000000');
      await user.type(screen.getByLabelText('密码'), 'password');
      await user.type(screen.getByLabelText('昵称（可选）'), 'Nick');
      await user.click(screen.getByRole('button', { name: '注册' }));

      await waitFor(() => {
        expect(currentPath).toBe('/app/onboarding');
      });
    });
  });

  describe('Chat Flow', () => {
    it('loads conversations, selects one, sends message', async () => {
      const conv: Conversation = { id: 1, title: '测试对话', scene: '', is_active: true, created_at: '' };
      const msgs: Message[] = [
        { id: 1, conversation_id: 1, role: 'user', content: '你好', emotion: '', created_at: '2026-01-01T00:00:00Z' },
      ];
      const newMsg: Message = { id: 2, conversation_id: 1, role: 'assistant', content: '你好！', emotion: '', created_at: '2026-01-01T00:01:00Z' };

      vi.mocked(chatApi.listConversations).mockResolvedValue([conv]);
      vi.mocked(chatApi.getMessages).mockResolvedValue(msgs);
      vi.mocked(chatApi.sendMessage).mockResolvedValue(newMsg);
      Element.prototype.scrollIntoView = vi.fn();

      render(<Chat />);

      await waitFor(() => {
        expect(screen.getByText('测试对话')).toBeInTheDocument();
      });

      const user = userEvent.setup();
      await user.click(screen.getByText('测试对话'));

      await waitFor(() => {
        expect(screen.getByText('你好')).toBeInTheDocument();
      });

      await user.type(screen.getByPlaceholderText('输入消息...'), '新消息');
      await user.click(screen.getByRole('button', { name: '发送' }));

      await waitFor(() => {
        expect(chatApi.sendMessage).toHaveBeenCalledWith(1, '新消息');
      });
    });
  });

  describe('Memory CRUD Flow', () => {
    it('creates memory, sees in list, deletes it', async () => {
      const existingMemory: Memory = {
        id: 1, memory_type: 'episodic', content: '旧记忆', importance: 5, source: 'manual', is_private: false, created_at: '2026-01-01T00:00:00Z',
      };
      const newMemory: Memory = {
        id: 2, memory_type: 'semantic', content: '新记忆', importance: 5, source: 'manual', is_private: false, created_at: '2026-01-02T00:00:00Z',
      };

      vi.mocked(memoryApi.listMemories).mockResolvedValue([existingMemory]);
      vi.mocked(memoryApi.createMemory).mockResolvedValue(newMemory);
      vi.mocked(memoryApi.deleteMemory).mockResolvedValue(undefined);

      render(<Memories />);

      await waitFor(() => {
        expect(screen.getByText('旧记忆')).toBeInTheDocument();
      });

      const user = userEvent.setup();
      await user.selectOptions(screen.getByLabelText('类型'), 'semantic');
      await user.type(screen.getByLabelText('内容'), '新记忆');
      await user.click(screen.getByRole('button', { name: '添加' }));

      await waitFor(() => {
        expect(screen.getByText('新记忆')).toBeInTheDocument();
      });

      const deleteButtons = screen.getAllByText('删除');
      await user.click(deleteButtons[0]);

      await waitFor(() => {
        expect(memoryApi.deleteMemory).toHaveBeenCalled();
      });
    });
  });
});

import client from '@/api/client';
import { register, login, refreshToken } from '@/api/auth';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('auth API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('register', () => {
    it('posts to /auth/register with username, password, nickname', async () => {
      const user = { id: 1, username: 'testuser', nickname: 'Test' };
      vi.mocked(client.post).mockResolvedValue(user);

      const result = await register('testuser', 'pass123', 'Test');
      expect(client.post).toHaveBeenCalledWith('/auth/register', {
        username: 'testuser',
        password: 'pass123',
        nickname: 'Test',
      });
      expect(result).toEqual(user);
    });

    it('posts without nickname when omitted', async () => {
      vi.mocked(client.post).mockResolvedValue({});
      await register('testuser', 'pass123');
      expect(client.post).toHaveBeenCalledWith('/auth/register', {
        username: 'testuser',
        password: 'pass123',
        nickname: undefined,
      });
    });
  });

  describe('login', () => {
    it('posts to /auth/login with username and password', async () => {
      const tokens = { access_token: 'at', refresh_token: 'rt', token_type: 'bearer' };
      vi.mocked(client.post).mockResolvedValue(tokens);

      const result = await login('testuser', 'pass123');
      expect(client.post).toHaveBeenCalledWith('/auth/login', {
        username: 'testuser',
        password: 'pass123',
      });
      expect(result).toEqual(tokens);
    });
  });

  describe('refreshToken', () => {
    it('posts to /auth/refresh with token', async () => {
      const tokens = { access_token: 'new-at', refresh_token: 'new-rt', token_type: 'bearer' };
      vi.mocked(client.post).mockResolvedValue(tokens);

      const result = await refreshToken('old-rt');
      expect(client.post).toHaveBeenCalledWith('/auth/refresh', { token: 'old-rt' });
      expect(result).toEqual(tokens);
    });
  });
});

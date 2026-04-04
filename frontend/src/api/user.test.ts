import client from '@/api/client';
import { getProfile, updateProfile, changePassword, completeOnboarding } from '@/api/user';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('user API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('getProfile', () => {
    it('gets /users/me', async () => {
      const user = { id: 1, username: 'testuser', nickname: 'Test' };
      vi.mocked(client.get).mockResolvedValue(user);

      const result = await getProfile();
      expect(client.get).toHaveBeenCalledWith('/users/me');
      expect(result).toEqual(user);
    });
  });

  describe('updateProfile', () => {
    it('puts /users/me with partial data', async () => {
      const updated = { id: 1, username: 'testuser', nickname: 'New', email: 'a@b.com' };
      vi.mocked(client.put).mockResolvedValue(updated);

      const result = await updateProfile({ nickname: 'New', email: 'a@b.com' });
      expect(client.put).toHaveBeenCalledWith('/users/me', { nickname: 'New', email: 'a@b.com' });
      expect(result).toEqual(updated);
    });
  });

  describe('changePassword', () => {
    it('puts /users/me/password with old and new password', async () => {
      vi.mocked(client.put).mockResolvedValue(undefined);

      await changePassword('old123', 'new456');
      expect(client.put).toHaveBeenCalledWith('/users/me/password', {
        old_password: 'old123',
        new_password: 'new456',
      });
    });
  });

  describe('completeOnboarding', () => {
    it('puts /users/me/onboarding', async () => {
      vi.mocked(client.put).mockResolvedValue(undefined);

      await completeOnboarding();
      expect(client.put).toHaveBeenCalledWith('/users/me/onboarding');
    });
  });
});

import client from '@/api/client';
import {
  listUsers,
  toggleUserStatus,
  getSettings,
  updateSettings,
  listAuditLogs,
} from '@/api/admin';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('admin API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('listUsers', () => {
    it('gets /admin/users with skip and limit params', async () => {
      const users = [{ id: 1, username: 'testuser' }];
      vi.mocked(client.get).mockResolvedValue(users);

      const result = await listUsers(0, 10);
      expect(client.get).toHaveBeenCalledWith('/admin/users', { params: { skip: 0, limit: 10 } });
      expect(result).toEqual(users);
    });

    it('gets /admin/users without params when omitted', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      await listUsers();
      expect(client.get).toHaveBeenCalledWith('/admin/users', { params: { skip: undefined, limit: undefined } });
    });
  });

  describe('toggleUserStatus', () => {
    it('puts /admin/users/:id/status with status', async () => {
      const updated = { id: 3, status: 'disabled' };
      vi.mocked(client.put).mockResolvedValue(updated);

      const result = await toggleUserStatus(3, 'disabled');
      expect(client.put).toHaveBeenCalledWith('/admin/users/3/status', { status: 'disabled' });
      expect(result).toEqual(updated);
    });
  });

  describe('getSettings', () => {
    it('gets /admin/settings without params when no category', async () => {
      const configs = [{ id: '1', key: 'llm.provider' }];
      vi.mocked(client.get).mockResolvedValue(configs);

      const result = await getSettings();
      expect(client.get).toHaveBeenCalledWith('/admin/settings', { params: {} });
      expect(result).toEqual(configs);
    });

    it('gets /admin/settings with category param', async () => {
      vi.mocked(client.get).mockResolvedValue([]);

      await getSettings('llm');
      expect(client.get).toHaveBeenCalledWith('/admin/settings', { params: { category: 'llm' } });
    });
  });

  describe('updateSettings', () => {
    it('puts /admin/settings with items', async () => {
      const items = [{ key: 'llm.provider', value: 'openai' }];
      const updated = [{ id: '1', key: 'llm.provider', value: 'openai' }];
      vi.mocked(client.put).mockResolvedValue(updated);

      const result = await updateSettings(items);
      expect(client.put).toHaveBeenCalledWith('/admin/settings', { items });
      expect(result).toEqual(updated);
    });
  });

  describe('listAuditLogs', () => {
    it('gets /admin/audit-logs with skip and limit', async () => {
      const logs = [{ id: 'log1', action: 'login' }];
      vi.mocked(client.get).mockResolvedValue(logs);

      const result = await listAuditLogs(0, 50);
      expect(client.get).toHaveBeenCalledWith('/admin/audit-logs', { params: { skip: 0, limit: 50 } });
      expect(result).toEqual(logs);
    });

    it('gets /admin/audit-logs without params when omitted', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      await listAuditLogs();
      expect(client.get).toHaveBeenCalledWith('/admin/audit-logs', { params: { skip: undefined, limit: undefined } });
    });
  });
});

import client from '@/api/client';
import { getWill, updateWill, listHeirs, addHeir, removeHeir } from '@/api/ethics';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('ethics API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('getWill', () => {
    it('gets /ethics/will', async () => {
      const will = { id: 1, action: 'archive', trigger_type: 'inactivity', trigger_days: 365, is_active: false, legal_notice_accepted: false };
      vi.mocked(client.get).mockResolvedValue(will);

      const result = await getWill();
      expect(client.get).toHaveBeenCalledWith('/ethics/will');
      expect(result).toEqual(will);
    });
  });

  describe('updateWill', () => {
    it('puts /ethics/will with data', async () => {
      const data = { action: 'delete', trigger_days: 180 };
      vi.mocked(client.put).mockResolvedValue({ id: 1, ...data });

      const result = await updateWill(data);
      expect(client.put).toHaveBeenCalledWith('/ethics/will', data);
      expect(result).toEqual({ id: 1, ...data });
    });
  });

  describe('listHeirs', () => {
    it('gets /ethics/heirs', async () => {
      const heirs = [{ id: 1, name: 'John' }];
      vi.mocked(client.get).mockResolvedValue(heirs);

      const result = await listHeirs();
      expect(client.get).toHaveBeenCalledWith('/ethics/heirs');
      expect(result).toEqual(heirs);
    });
  });

  describe('addHeir', () => {
    it('posts to /ethics/heirs with data', async () => {
      const data = { name: 'Jane', contact: 'jane@test.com', access_level: 'read', priority: 1 };
      vi.mocked(client.post).mockResolvedValue({ id: 2, ...data });

      const result = await addHeir(data);
      expect(client.post).toHaveBeenCalledWith('/ethics/heirs', data);
      expect(result).toEqual({ id: 2, ...data });
    });
  });

  describe('removeHeir', () => {
    it('deletes /ethics/heirs/:id', async () => {
      vi.mocked(client.delete).mockResolvedValue(undefined);
      await removeHeir(5);
      expect(client.delete).toHaveBeenCalledWith('/ethics/heirs/5');
    });
  });
});

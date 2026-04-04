import client from '@/api/client';
import { createSnapshot, listSnapshots, createCapsule, listCapsules } from '@/api/growth';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('growth API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('createSnapshot', () => {
    it('posts to /growth/snapshots with label', async () => {
      const snap = { id: 1, label: '2026春', personality_data: {}, memory_count: 10, knowledge_count: 5, created_at: '' };
      vi.mocked(client.post).mockResolvedValue(snap);

      const result = await createSnapshot('2026春');
      expect(client.post).toHaveBeenCalledWith('/growth/snapshots', { label: '2026春' });
      expect(result).toEqual(snap);
    });
  });

  describe('listSnapshots', () => {
    it('gets /growth/snapshots', async () => {
      const list = [{ id: 1 }];
      vi.mocked(client.get).mockResolvedValue(list);

      const result = await listSnapshots();
      expect(client.get).toHaveBeenCalledWith('/growth/snapshots');
      expect(result).toEqual(list);
    });
  });

  describe('createCapsule', () => {
    it('posts to /growth/capsules with data', async () => {
      const data = { content: 'hello future', capsule_type: 'message', target_person: 'me', unlock_date: '2030-01-01' };
      vi.mocked(client.post).mockResolvedValue({ id: 1, ...data, is_unlocked: false, created_at: '' });

      const result = await createCapsule(data);
      expect(client.post).toHaveBeenCalledWith('/growth/capsules', data);
      expect(result).toHaveProperty('id', 1);
    });
  });

  describe('listCapsules', () => {
    it('gets /growth/capsules', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      const result = await listCapsules();
      expect(client.get).toHaveBeenCalledWith('/growth/capsules');
      expect(result).toEqual([]);
    });
  });
});

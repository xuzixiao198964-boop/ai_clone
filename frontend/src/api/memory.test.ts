import client from '@/api/client';
import { createMemory, listMemories, searchMemories, deleteMemory } from '@/api/memory';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('memory API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('createMemory', () => {
    it('posts to /memories with data', async () => {
      const data = { memory_type: 'episodic', content: 'test', importance: 5 };
      const created = { id: 1, ...data, source: 'manual', is_private: false, created_at: '' };
      vi.mocked(client.post).mockResolvedValue(created);

      const result = await createMemory(data);
      expect(client.post).toHaveBeenCalledWith('/memories', data);
      expect(result).toEqual(created);
    });
  });

  describe('listMemories', () => {
    it('gets /memories', async () => {
      const list = [{ id: 1 }, { id: 2 }];
      vi.mocked(client.get).mockResolvedValue(list);

      const result = await listMemories();
      expect(client.get).toHaveBeenCalledWith('/memories');
      expect(result).toEqual(list);
    });
  });

  describe('searchMemories', () => {
    it('gets /memories/search with query param', async () => {
      const results = [{ id: 1 }];
      vi.mocked(client.get).mockResolvedValue(results);

      const result = await searchMemories('keyword');
      expect(client.get).toHaveBeenCalledWith('/memories/search', { params: { query: 'keyword', type: undefined } });
      expect(result).toEqual(results);
    });

    it('passes type param when provided', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      await searchMemories('keyword', 'episodic');
      expect(client.get).toHaveBeenCalledWith('/memories/search', { params: { query: 'keyword', type: 'episodic' } });
    });
  });

  describe('deleteMemory', () => {
    it('deletes /memories/:id', async () => {
      vi.mocked(client.delete).mockResolvedValue(undefined);

      await deleteMemory(42);
      expect(client.delete).toHaveBeenCalledWith('/memories/42');
    });
  });
});

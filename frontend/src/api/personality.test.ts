import client from '@/api/client';
import { submitTest, getProfile, listScenes } from '@/api/personality';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('personality API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('submitTest', () => {
    it('posts to /personality/test with answers', async () => {
      const answers = { q1: 7, q2: 3 };
      const profile = { id: 1, dimensions: {}, core_tags: [], taboos: [], version: 1 };
      vi.mocked(client.post).mockResolvedValue(profile);

      const result = await submitTest(answers);
      expect(client.post).toHaveBeenCalledWith('/personality/test', { answers });
      expect(result).toEqual(profile);
    });
  });

  describe('getProfile', () => {
    it('gets /personality/profile', async () => {
      const profile = { id: 1, dimensions: {}, core_tags: ['tag'], taboos: [], version: 2 };
      vi.mocked(client.get).mockResolvedValue(profile);

      const result = await getProfile();
      expect(client.get).toHaveBeenCalledWith('/personality/profile');
      expect(result).toEqual(profile);
    });
  });

  describe('listScenes', () => {
    it('gets /personality/scenes', async () => {
      const scenes = [{ id: 1, scene_name: 'casual', config: {} }];
      vi.mocked(client.get).mockResolvedValue(scenes);

      const result = await listScenes();
      expect(client.get).toHaveBeenCalledWith('/personality/scenes');
      expect(result).toEqual(scenes);
    });
  });
});

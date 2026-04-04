import client from '@/api/client';
import { analyzeText, getTrend } from '@/api/emotion';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('emotion API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('analyzeText', () => {
    it('posts to /emotions/analyze with text', async () => {
      const result = { emotion_type: 'happy', intensity: 0.8, confidence: 0.9, trigger: 'good news' };
      vi.mocked(client.post).mockResolvedValue(result);

      const data = await analyzeText('I am happy');
      expect(client.post).toHaveBeenCalledWith('/emotions/analyze', { text: 'I am happy' });
      expect(data).toEqual(result);
    });
  });

  describe('getTrend', () => {
    it('extracts records from trend response', async () => {
      const records = [{ id: 1, emotion_type: 'happy' }];
      vi.mocked(client.get).mockResolvedValue({ records, period: '7d' });

      const data = await getTrend(7);
      expect(client.get).toHaveBeenCalledWith('/emotions/trend', { params: { days: 7 } });
      expect(data).toEqual(records);
    });

    it('returns empty array when response has no records', async () => {
      vi.mocked(client.get).mockResolvedValue({});
      const data = await getTrend();
      expect(client.get).toHaveBeenCalledWith('/emotions/trend', { params: { days: undefined } });
      expect(data).toEqual([]);
    });

    it('returns empty array when response is null', async () => {
      vi.mocked(client.get).mockResolvedValue(null);
      const data = await getTrend(14);
      expect(data).toEqual([]);
    });
  });
});

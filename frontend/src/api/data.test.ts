import client from '@/api/client';
import { uploadFile, listImports } from '@/api/data';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('data API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('uploadFile', () => {
    it('posts FormData to /data/import with multipart header', async () => {
      const file = new File(['content'], 'test.csv', { type: 'text/csv' });
      const record = { id: 1, file_name: 'test.csv', file_type: 'csv', file_size: 7, status: 'pending', created_at: '' };
      vi.mocked(client.post).mockResolvedValue(record);

      const result = await uploadFile(file);

      expect(client.post).toHaveBeenCalledWith(
        '/data/import',
        expect.any(FormData),
        { headers: { 'Content-Type': 'multipart/form-data' } },
      );
      const formData = vi.mocked(client.post).mock.calls[0][1] as FormData;
      expect(formData.get('file')).toBe(file);
      expect(result).toEqual(record);
    });
  });

  describe('listImports', () => {
    it('gets /data/imports', async () => {
      const list = [{ id: 1, file_name: 'data.json' }];
      vi.mocked(client.get).mockResolvedValue(list);

      const result = await listImports();
      expect(client.get).toHaveBeenCalledWith('/data/imports');
      expect(result).toEqual(list);
    });
  });
});

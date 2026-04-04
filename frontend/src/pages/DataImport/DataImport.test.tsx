import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DataImport from '@/pages/DataImport/DataImport';
import * as dataApi from '@/api/data';
import type { DataImport as DataImportType } from '@/types';

vi.mock('@/api/data', () => ({
  uploadFile: vi.fn(),
  listImports: vi.fn(),
}));

const mockImports: DataImportType[] = [
  { id: 1, file_name: 'data.json', file_type: 'json', file_size: 1024, status: 'completed', created_at: '2026-01-01T00:00:00Z' },
  { id: 2, file_name: 'big.csv', file_type: 'csv', file_size: 2 * 1024 * 1024, status: 'pending', created_at: '2026-01-02T00:00:00Z' },
  { id: 3, file_name: 'tiny.txt', file_type: 'txt', file_size: 500, status: 'failed', created_at: '2026-01-03T00:00:00Z' },
];

describe('DataImport', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(dataApi.listImports).mockResolvedValue(mockImports);
  });

  it('loads import records on mount', async () => {
    render(<DataImport />);
    await waitFor(() => {
      expect(dataApi.listImports).toHaveBeenCalled();
    });
    expect(screen.getByText('data.json')).toBeInTheDocument();
    expect(screen.getByText('big.csv')).toBeInTheDocument();
  });

  it('formats file sizes correctly', async () => {
    render(<DataImport />);
    await waitFor(() => {
      expect(screen.getByText('1.0 KB')).toBeInTheDocument();
      expect(screen.getByText('2.0 MB')).toBeInTheDocument();
      expect(screen.getByText('500 B')).toBeInTheDocument();
    });
  });

  it('shows empty state when no imports', async () => {
    vi.mocked(dataApi.listImports).mockResolvedValue([]);
    render(<DataImport />);
    await waitFor(() => {
      expect(screen.getByText('暂无导入记录')).toBeInTheDocument();
    });
  });

  it('uploads a file', async () => {
    const newRecord: DataImportType = { id: 4, file_name: 'upload.csv', file_type: 'csv', file_size: 512, status: 'pending', created_at: '' };
    vi.mocked(dataApi.uploadFile).mockResolvedValue(newRecord);
    render(<DataImport />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('上传')).toBeInTheDocument();
    });

    const file = new File(['content'], 'upload.csv', { type: 'text/csv' });
    const fileInput = screen.getByRole('button', { name: '上传' }).parentElement!.querySelector('input[type="file"]') as HTMLInputElement;
    await user.upload(fileInput, file);
    await user.click(screen.getByRole('button', { name: '上传' }));

    await waitFor(() => {
      expect(dataApi.uploadFile).toHaveBeenCalledWith(file);
    });
  });

  it('does not upload when no file selected', async () => {
    render(<DataImport />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '上传' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '上传' }));
    expect(dataApi.uploadFile).not.toHaveBeenCalled();
  });

  it('shows error when upload fails', async () => {
    vi.mocked(dataApi.uploadFile).mockRejectedValue(new Error('fail'));
    render(<DataImport />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '上传' })).toBeInTheDocument();
    });

    const file = new File(['content'], 'bad.csv', { type: 'text/csv' });
    const fileInput = screen.getByRole('button', { name: '上传' }).parentElement!.querySelector('input[type="file"]') as HTMLInputElement;
    await user.upload(fileInput, file);
    await user.click(screen.getByRole('button', { name: '上传' }));

    await waitFor(() => {
      expect(screen.getByText('上传失败')).toBeInTheDocument();
    });
  });

  it('shows error when loading imports fails', async () => {
    vi.mocked(dataApi.listImports).mockRejectedValue(new Error('fail'));
    render(<DataImport />);
    await waitFor(() => {
      expect(screen.getByText('加载导入记录失败')).toBeInTheDocument();
    });
  });

  it('shows loading state', () => {
    vi.mocked(dataApi.listImports).mockReturnValue(new Promise(() => {}));
    render(<DataImport />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });
});

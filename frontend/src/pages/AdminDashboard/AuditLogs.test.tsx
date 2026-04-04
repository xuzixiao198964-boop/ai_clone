import { render, screen, waitFor } from '@testing-library/react';
import AuditLogs from '@/pages/AdminDashboard/AuditLogs';
import * as adminApi from '@/api/admin';
import type { AuditLog } from '@/types';

vi.mock('@/api/admin', () => ({
  listAuditLogs: vi.fn(),
}));

const mockLogs: AuditLog[] = [
  {
    id: 'log1', user_id: 'u1', action: 'login', resource_type: 'auth',
    resource_id: null, detail: null, ip_address: '192.168.1.1', created_at: '2026-01-01T00:00:00Z',
  },
  {
    id: 'log2', user_id: null, action: 'create_key', resource_type: 'api_key',
    resource_id: 'k1', detail: { name: 'test' }, ip_address: null, created_at: '2026-01-02T00:00:00Z',
  },
];

describe('AuditLogs', () => {
  beforeEach(() => vi.clearAllMocks());

  it('loads and displays logs', async () => {
    vi.mocked(adminApi.listAuditLogs).mockResolvedValue(mockLogs);
    render(<AuditLogs />);

    await waitFor(() => {
      expect(screen.getByText('login')).toBeInTheDocument();
    });
    expect(screen.getByText('create_key')).toBeInTheDocument();
    expect(screen.getByText('192.168.1.1')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    vi.mocked(adminApi.listAuditLogs).mockReturnValue(new Promise(() => {}));
    render(<AuditLogs />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });

  it('shows error on failure', async () => {
    vi.mocked(adminApi.listAuditLogs).mockRejectedValue(new Error('fail'));
    render(<AuditLogs />);

    await waitFor(() => {
      expect(screen.getByText('加载审计日志失败')).toBeInTheDocument();
    });
  });

  it('shows empty state', async () => {
    vi.mocked(adminApi.listAuditLogs).mockResolvedValue([]);
    render(<AuditLogs />);

    await waitFor(() => {
      expect(screen.getByText('暂无审计日志')).toBeInTheDocument();
    });
  });

  it('displays dash for null values', async () => {
    vi.mocked(adminApi.listAuditLogs).mockResolvedValue(mockLogs);
    render(<AuditLogs />);

    await waitFor(() => {
      expect(screen.getByText('login')).toBeInTheDocument();
    });

    const dashes = screen.getAllByText('-');
    expect(dashes.length).toBeGreaterThanOrEqual(1);
  });

  it('calls listAuditLogs with params', async () => {
    vi.mocked(adminApi.listAuditLogs).mockResolvedValue([]);
    render(<AuditLogs />);

    await waitFor(() => {
      expect(adminApi.listAuditLogs).toHaveBeenCalledWith(0, 100);
    });
  });
});

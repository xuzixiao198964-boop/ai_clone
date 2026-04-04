import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import SystemSettings from '@/pages/AdminDashboard/SystemSettings';
import * as adminApi from '@/api/admin';
import type { SystemConfig } from '@/types';

vi.mock('@/api/admin', () => ({
  getSettings: vi.fn(),
  updateSettings: vi.fn(),
}));

const mockConfigs: SystemConfig[] = [
  { id: '1', key: 'llm.provider', value: 'openai', category: 'llm', label: 'LLM 服务商', description: '选择LLM服务商', is_secret: false, sort_order: 1, updated_at: '2026-04-02T00:00:00Z' },
  { id: '2', key: 'llm.api_key', value: '••••••xxxx', category: 'llm', label: 'LLM API Key', description: 'API密钥', is_secret: true, sort_order: 2, updated_at: '2026-04-02T00:00:00Z' },
  { id: '3', key: 'llm.model', value: 'gpt-4o-mini', category: 'llm', label: '模型名称', description: '使用的模型', is_secret: false, sort_order: 3, updated_at: '2026-04-02T00:00:00Z' },
  { id: '4', key: 'system.site_name', value: 'AI Clone', category: 'system', label: '站点名称', description: '网站名称', is_secret: false, sort_order: 1, updated_at: '2026-04-02T00:00:00Z' },
];

describe('SystemSettings', () => {
  beforeEach(() => vi.clearAllMocks());

  it('renders loading state', () => {
    vi.mocked(adminApi.getSettings).mockReturnValue(new Promise(() => {}));
    render(<SystemSettings />);
    expect(screen.getByText('加载中...')).toBeInTheDocument();
  });

  it('renders all config categories after load', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByText('大语言模型 (LLM) 配置')).toBeInTheDocument();
    });
    expect(screen.getByText('系统设置')).toBeInTheDocument();
  });

  it('renders config items with labels', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByText('LLM 服务商')).toBeInTheDocument();
    });
    expect(screen.getByText('LLM API Key')).toBeInTheDocument();
    expect(screen.getByText('模型名称')).toBeInTheDocument();
    expect(screen.getByText('站点名称')).toBeInTheDocument();
  });

  it('masks secret fields with password input', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('LLM API Key')).toBeInTheDocument();
    });

    const secretInput = screen.getByLabelText('LLM API Key');
    expect(secretInput).toHaveAttribute('type', 'password');
  });

  it('toggling show/hide on secret fields works', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('LLM API Key')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const toggleBtn = screen.getByRole('button', { name: '显示' });
    await user.click(toggleBtn);

    expect(screen.getByLabelText('LLM API Key')).toHaveAttribute('type', 'text');

    await user.click(screen.getByRole('button', { name: '隐藏' }));
    expect(screen.getByLabelText('LLM API Key')).toHaveAttribute('type', 'password');
  });

  it('editing and saving a category calls updateSettings with correct data', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    const updatedConfigs = [{ ...mockConfigs[0], value: 'anthropic' }];
    vi.mocked(adminApi.updateSettings).mockResolvedValue(updatedConfigs);

    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('LLM 服务商')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const providerInput = screen.getByLabelText('LLM 服务商');
    await user.clear(providerInput);
    await user.type(providerInput, 'anthropic');

    const saveButtons = screen.getAllByText('保存设置');
    await user.click(saveButtons[0]);

    await waitFor(() => {
      expect(adminApi.updateSettings).toHaveBeenCalledWith([
        { key: 'llm.provider', value: 'anthropic' },
      ]);
    });
  });

  it('shows success message after save', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue([mockConfigs[3]]);
    vi.mocked(adminApi.updateSettings).mockResolvedValue([{ ...mockConfigs[3], value: 'New Name' }]);

    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('站点名称')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const input = screen.getByLabelText('站点名称');
    await user.clear(input);
    await user.type(input, 'New Name');
    await user.click(screen.getByText('保存设置'));

    await waitFor(() => {
      expect(screen.getByText('配置已保存')).toBeInTheDocument();
    });
  });

  it('shows LLM-specific success message after saving LLM settings', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    vi.mocked(adminApi.updateSettings).mockResolvedValue([{ ...mockConfigs[0], value: 'anthropic' }]);

    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('LLM 服务商')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const providerInput = screen.getByLabelText('LLM 服务商');
    await user.clear(providerInput);
    await user.type(providerInput, 'anthropic');

    const saveButtons = screen.getAllByText('保存设置');
    await user.click(saveButtons[0]);

    await waitFor(() => {
      expect(screen.getByText('LLM配置已保存。LLM配置更改将在下次对话请求时生效')).toBeInTheDocument();
    });
  });

  it('shows error message on save failure', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue([mockConfigs[3]]);
    vi.mocked(adminApi.updateSettings).mockRejectedValue(new Error('fail'));

    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByLabelText('站点名称')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const input = screen.getByLabelText('站点名称');
    await user.clear(input);
    await user.type(input, 'Changed');
    await user.click(screen.getByText('保存设置'));

    await waitFor(() => {
      expect(screen.getByText('保存配置失败')).toBeInTheDocument();
    });
  });

  it('shows no-changes message when saving without edits', async () => {
    vi.mocked(adminApi.getSettings).mockResolvedValue(mockConfigs);
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByText('大语言模型 (LLM) 配置')).toBeInTheDocument();
    });

    const user = userEvent.setup();
    const saveButtons = screen.getAllByText('保存设置');
    await user.click(saveButtons[0]);

    await waitFor(() => {
      expect(screen.getByText('没有需要保存的更改')).toBeInTheDocument();
    });
    expect(adminApi.updateSettings).not.toHaveBeenCalled();
  });

  it('shows error message on load failure', async () => {
    vi.mocked(adminApi.getSettings).mockRejectedValue(new Error('fail'));
    render(<SystemSettings />);

    await waitFor(() => {
      expect(screen.getByText('加载系统配置失败')).toBeInTheDocument();
    });
  });
});

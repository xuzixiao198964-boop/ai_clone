import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Ethics from '@/pages/Ethics/Ethics';
import * as ethicsApi from '@/api/ethics';
import type { DigitalWill, Heir } from '@/types';

vi.mock('@/api/ethics', () => ({
  getWill: vi.fn(),
  updateWill: vi.fn(),
  listHeirs: vi.fn(),
  addHeir: vi.fn(),
  removeHeir: vi.fn(),
}));

const mockWill: DigitalWill = {
  id: 1,
  action: 'archive',
  trigger_type: 'inactivity',
  trigger_days: 365,
  is_active: true,
  legal_notice_accepted: true,
};

const mockHeirs: Heir[] = [
  { id: 1, name: '张三', contact: '13900000000', access_level: 'read', priority: 1 },
];

describe('Ethics', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(ethicsApi.getWill).mockResolvedValue(mockWill);
    vi.mocked(ethicsApi.listHeirs).mockResolvedValue(mockHeirs);
  });

  it('loads will and heirs on mount', async () => {
    render(<Ethics />);
    await waitFor(() => {
      expect(ethicsApi.getWill).toHaveBeenCalled();
      expect(ethicsApi.listHeirs).toHaveBeenCalled();
    });
    expect(screen.getByText('张三')).toBeInTheDocument();
  });

  it('populates will form when will exists', async () => {
    render(<Ethics />);
    await waitFor(() => {
      expect((screen.getByLabelText('触发天数') as HTMLInputElement).value).toBe('365');
    });
  });

  it('handles null will response', async () => {
    vi.mocked(ethicsApi.getWill).mockResolvedValue(null);
    render(<Ethics />);
    await waitFor(() => {
      expect((screen.getByLabelText('触发天数') as HTMLInputElement).value).toBe('365');
    });
  });

  it('saves will settings', async () => {
    vi.mocked(ethicsApi.updateWill).mockResolvedValue(mockWill);
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '保存设置' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '保存设置' }));

    await waitFor(() => {
      expect(ethicsApi.updateWill).toHaveBeenCalled();
    });
    expect(screen.getByText('遗嘱设置已保存')).toBeInTheDocument();
  });

  it('shows error when saving will fails', async () => {
    vi.mocked(ethicsApi.updateWill).mockRejectedValue(new Error('fail'));
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '保存设置' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '保存设置' }));

    await waitFor(() => {
      expect(screen.getByText('保存失败')).toBeInTheDocument();
    });
  });

  it('adds an heir', async () => {
    vi.mocked(ethicsApi.addHeir).mockResolvedValue({
      id: 2, name: '李四', contact: 'lisi@test.com', access_level: 'read', priority: 1,
    });
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('姓名')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('姓名'), '李四');
    await user.type(screen.getByLabelText('联系方式'), 'lisi@test.com');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(ethicsApi.addHeir).toHaveBeenCalled();
    });
  });

  it('removes an heir', async () => {
    vi.mocked(ethicsApi.removeHeir).mockResolvedValue(undefined);
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('张三')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '删除' }));

    await waitFor(() => {
      expect(ethicsApi.removeHeir).toHaveBeenCalledWith(1);
    });
  });

  it('shows error when loading fails', async () => {
    vi.mocked(ethicsApi.getWill).mockRejectedValue(new Error('fail'));
    render(<Ethics />);
    await waitFor(() => {
      expect(screen.getByText('加载失败')).toBeInTheDocument();
    });
  });

  it('shows error when adding heir fails', async () => {
    vi.mocked(ethicsApi.addHeir).mockRejectedValue(new Error('fail'));
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('姓名')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('姓名'), 'X');
    await user.type(screen.getByLabelText('联系方式'), 'Y');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('添加继承人失败')).toBeInTheDocument();
    });
  });

  it('shows error when removing heir fails', async () => {
    vi.mocked(ethicsApi.removeHeir).mockRejectedValue(new Error('fail'));
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('张三')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '删除' }));

    await waitFor(() => {
      expect(screen.getByText('删除失败')).toBeInTheDocument();
    });
  });

  it('shows empty heirs state', async () => {
    vi.mocked(ethicsApi.listHeirs).mockResolvedValue([]);
    render(<Ethics />);
    await waitFor(() => {
      expect(screen.getByText('暂无继承人')).toBeInTheDocument();
    });
  });

  it('changes will form fields including checkboxes and numbers', async () => {
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('处置方式')).toBeInTheDocument();
    });

    await user.selectOptions(screen.getByLabelText('处置方式'), 'delete');
    await user.selectOptions(screen.getByLabelText('触发类型'), 'manual');
    fireEvent.change(screen.getByLabelText('触发天数'), { target: { value: '180' } });
    await user.click(screen.getByLabelText('启用遗嘱'));
    await user.click(screen.getByLabelText('我已阅读并接受法律声明'));
  });

  it('changes heir form fields', async () => {
    render(<Ethics />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('姓名')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('姓名'), 'X');
    await user.type(screen.getByLabelText('联系方式'), 'Y');
    await user.selectOptions(screen.getByLabelText('权限'), 'write');
    fireEvent.change(screen.getByLabelText('优先级'), { target: { value: '2' } });
  });
});

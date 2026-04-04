import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Personality from '@/pages/Personality/Personality';
import * as personalityApi from '@/api/personality';
import type { PersonalityProfile, PersonalityScene } from '@/types';

vi.mock('@/api/personality', () => ({
  submitTest: vi.fn(),
  getProfile: vi.fn(),
  listScenes: vi.fn(),
}));

const mockProfile: PersonalityProfile = {
  id: 1,
  dimensions: { openness: 7 },
  core_tags: ['内向', '理性'],
  taboos: ['暴力'],
  version: 2,
};

const mockScenes: PersonalityScene[] = [
  { id: 1, scene_name: '日常聊天', config: {} },
  { id: 2, scene_name: '工作模式', config: {} },
];

describe('Personality', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(personalityApi.getProfile).mockResolvedValue(mockProfile);
    vi.mocked(personalityApi.listScenes).mockResolvedValue(mockScenes);
  });

  it('loads profile and scenes on mount', async () => {
    render(<Personality />);
    await waitFor(() => {
      expect(personalityApi.getProfile).toHaveBeenCalled();
      expect(personalityApi.listScenes).toHaveBeenCalled();
    });
    expect(screen.getByText('当前画像 (v2)')).toBeInTheDocument();
    expect(screen.getByText('内向')).toBeInTheDocument();
    expect(screen.getByText('理性')).toBeInTheDocument();
  });

  it('shows taboos when present', async () => {
    render(<Personality />);
    await waitFor(() => {
      expect(screen.getByText('暴力')).toBeInTheDocument();
    });
    expect(screen.getByText(/禁忌/)).toBeInTheDocument();
  });

  it('hides taboos section when empty', async () => {
    vi.mocked(personalityApi.getProfile).mockResolvedValue({
      ...mockProfile,
      taboos: [],
    });
    render(<Personality />);
    await waitFor(() => {
      expect(screen.getByText('当前画像 (v2)')).toBeInTheDocument();
    });
    expect(screen.queryByText(/禁忌/)).not.toBeInTheDocument();
  });

  it('shows scenes table', async () => {
    render(<Personality />);
    await waitFor(() => {
      expect(screen.getByText('日常聊天')).toBeInTheDocument();
      expect(screen.getByText('工作模式')).toBeInTheDocument();
    });
  });

  it('renders test questions with sliders', async () => {
    render(<Personality />);
    await waitFor(() => {
      expect(screen.getByText(/你更喜欢独处还是社交/)).toBeInTheDocument();
    });
    expect(screen.getByText(/你做决定时更依赖逻辑还是直觉/)).toBeInTheDocument();
  });

  it('changes slider value via handleSlider', async () => {
    render(<Personality />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText(/你更喜欢独处还是社交/)).toBeInTheDocument();
    });

    const slider = screen.getByLabelText(/你更喜欢独处还是社交/);
    fireEvent.change(slider, { target: { value: '8' } });
    expect(screen.getByText(/你更喜欢独处还是社交.*\(8\)/)).toBeInTheDocument();
  });

  it('submits personality test', async () => {
    const newProfile = { ...mockProfile, version: 3 };
    vi.mocked(personalityApi.submitTest).mockResolvedValue(newProfile);
    render(<Personality />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '提交测试' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '提交测试' }));

    await waitFor(() => {
      expect(personalityApi.submitTest).toHaveBeenCalledWith(
        expect.objectContaining({ q1: 5, q2: 5, q3: 5, q4: 5, q5: 5 }),
      );
    });
  });

  it('shows error when test submission fails', async () => {
    vi.mocked(personalityApi.submitTest).mockRejectedValue(new Error('fail'));
    render(<Personality />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '提交测试' })).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '提交测试' }));

    await waitFor(() => {
      expect(screen.getByText('提交测试失败')).toBeInTheDocument();
    });
  });

  it('shows error when loadData catch block runs', async () => {
    vi.spyOn(Promise, 'allSettled').mockRejectedValueOnce(new Error('unexpected'));
    render(<Personality />);
    await waitFor(() => {
      expect(screen.getByText('加载失败')).toBeInTheDocument();
    });
  });

  it('handles profile load failure gracefully', async () => {
    vi.mocked(personalityApi.getProfile).mockRejectedValue(new Error('fail'));
    vi.mocked(personalityApi.listScenes).mockResolvedValue(mockScenes);
    render(<Personality />);

    await waitFor(() => {
      expect(screen.queryByText(/当前画像/)).not.toBeInTheDocument();
    });
    expect(screen.getByText('日常聊天')).toBeInTheDocument();
  });

  it('handles scenes load failure gracefully', async () => {
    vi.mocked(personalityApi.getProfile).mockResolvedValue(mockProfile);
    vi.mocked(personalityApi.listScenes).mockRejectedValue(new Error('fail'));
    render(<Personality />);

    await waitFor(() => {
      expect(screen.getByText('当前画像 (v2)')).toBeInTheDocument();
    });
    expect(screen.queryByText('场景配置')).not.toBeInTheDocument();
  });
});

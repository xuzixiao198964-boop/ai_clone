import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Emotions from '@/pages/Emotions/Emotions';
import * as emotionApi from '@/api/emotion';
import type { EmotionRecord } from '@/types';

vi.mock('@/api/emotion', () => ({
  analyzeText: vi.fn(),
  getTrend: vi.fn(),
}));

const mockTrend: EmotionRecord[] = [
  { id: 1, emotion_type: 'happy', intensity: 0.8, confidence: 0.9, trigger: '好消息', created_at: '2026-04-01T10:00:00Z' },
];

describe('Emotions', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(emotionApi.getTrend).mockResolvedValue(mockTrend);
  });

  it('loads trend on mount', async () => {
    render(<Emotions />);
    await waitFor(() => {
      expect(emotionApi.getTrend).toHaveBeenCalledWith(7);
    });
    expect(screen.getByText('happy')).toBeInTheDocument();
    expect(screen.getByText('好消息')).toBeInTheDocument();
  });

  it('shows empty trend message', async () => {
    vi.mocked(emotionApi.getTrend).mockResolvedValue([]);
    render(<Emotions />);
    await waitFor(() => {
      expect(screen.getByText('暂无数据')).toBeInTheDocument();
    });
  });

  it('analyzes text and shows result', async () => {
    vi.mocked(emotionApi.analyzeText).mockResolvedValue({
      emotion_type: 'joy',
      intensity: 0.9,
      confidence: 0.95,
      trigger: '开心事',
    });
    render(<Emotions />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('输入文本'), '今天非常开心');
    await user.click(screen.getByRole('button', { name: '分析' }));

    await waitFor(() => {
      expect(emotionApi.analyzeText).toHaveBeenCalledWith('今天非常开心');
    });
    expect(screen.getByText('joy')).toBeInTheDocument();
    expect(screen.getByText((_c, el) => el?.tagName === 'P' && el?.textContent === '置信度: 95.0%')).toBeInTheDocument();
    expect(screen.getByText((_c, el) => el?.tagName === 'P' && el?.textContent === '触发因素: 开心事')).toBeInTheDocument();
  });

  it('does not analyze empty text', async () => {
    render(<Emotions />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('输入文本'), '   ');
    await user.click(screen.getByRole('button', { name: '分析' }));

    expect(emotionApi.analyzeText).not.toHaveBeenCalled();
  });

  it('shows error when analysis fails', async () => {
    vi.mocked(emotionApi.analyzeText).mockRejectedValue(new Error('fail'));
    render(<Emotions />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('输入文本'), '测试');
    await user.click(screen.getByRole('button', { name: '分析' }));

    await waitFor(() => {
      expect(screen.getByText('分析失败')).toBeInTheDocument();
    });
  });

  it('changes trend days and reloads', async () => {
    render(<Emotions />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(emotionApi.getTrend).toHaveBeenCalledWith(7);
    });

    await user.selectOptions(screen.getByDisplayValue('近7天'), '14');

    await waitFor(() => {
      expect(emotionApi.getTrend).toHaveBeenCalledWith(14);
    });
  });

  it('shows error when trend loading fails', async () => {
    vi.mocked(emotionApi.getTrend).mockRejectedValue(new Error('fail'));
    render(<Emotions />);
    await waitFor(() => {
      expect(screen.getByText('加载情感趋势失败')).toBeInTheDocument();
    });
  });

  it('shows loading state during analysis', async () => {
    let resolveAnalyze!: (v: any) => void;
    vi.mocked(emotionApi.analyzeText).mockReturnValue(new Promise((r) => { resolveAnalyze = r; }));
    render(<Emotions />);
    const user = userEvent.setup();

    await user.type(screen.getByLabelText('输入文本'), '测试');
    await user.click(screen.getByRole('button', { name: '分析' }));

    expect(screen.getByRole('button', { name: '分析中...' })).toBeDisabled();

    resolveAnalyze({ emotion_type: 'neutral', intensity: 0.5, confidence: 0.5, trigger: '' });
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '分析' })).not.toBeDisabled();
    });
  });
});

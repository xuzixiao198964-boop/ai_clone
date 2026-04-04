import { render, screen } from '@testing-library/react';
import Features from '@/pages/Website/Features';

describe('Features', () => {
  it('renders header', () => {
    render(<Features />);
    expect(screen.getByText('核心功能')).toBeInTheDocument();
  });

  it('renders all 6 feature blocks', () => {
    render(<Features />);
    expect(screen.getByText('LLM对话')).toBeInTheDocument();
    expect(screen.getByText('记忆系统')).toBeInTheDocument();
    expect(screen.getByText('人格画像')).toBeInTheDocument();
    expect(screen.getByText('情感引擎')).toBeInTheDocument();
    expect(screen.getByText('知识图谱')).toBeInTheDocument();
    expect(screen.getByText('成长机制')).toBeInTheDocument();
  });

  it('renders subtitles for features', () => {
    render(<Features />);
    expect(screen.getByText('基于大语言模型的个性化对话')).toBeInTheDocument();
    expect(screen.getByText('长期记忆、事件记忆、偏好追踪')).toBeInTheDocument();
    expect(screen.getByText('5维度22指标的精准建模')).toBeInTheDocument();
  });

  it('renders descriptions for features', () => {
    render(<Features />);
    expect(screen.getByText(/利用先进的大语言模型技术/)).toBeInTheDocument();
    expect(screen.getByText(/多层级记忆架构/)).toBeInTheDocument();
  });

  it('renders alternating layout', () => {
    const { container } = render(<Features />);
    const blocks = container.querySelectorAll('.feature-block');
    expect(blocks.length).toBe(6);
    expect(blocks[1].className).toContain('feature-block-reverse');
    expect(blocks[0].className).not.toContain('feature-block-reverse');
  });
});

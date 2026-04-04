import { render, screen } from '@testing-library/react';
import About from '@/pages/Website/About';

describe('About', () => {
  it('renders header', () => {
    render(<About />);
    expect(screen.getByText('关于我们')).toBeInTheDocument();
  });

  it('renders mission section', () => {
    render(<About />);
    expect(screen.getByText('我们的使命')).toBeInTheDocument();
    expect(screen.getByText(/致力于利用前沿人工智能技术/)).toBeInTheDocument();
  });

  it('renders technology section', () => {
    render(<About />);
    expect(screen.getByText('技术架构')).toBeInTheDocument();
    expect(screen.getByText('大语言模型')).toBeInTheDocument();
    expect(screen.getByText('记忆引擎')).toBeInTheDocument();
    expect(screen.getByText('人格建模')).toBeInTheDocument();
    expect(screen.getByText('情感计算')).toBeInTheDocument();
  });

  it('renders privacy section', () => {
    render(<About />);
    expect(screen.getByText('隐私与安全')).toBeInTheDocument();
    expect(screen.getByText(/端到端加密存储/)).toBeInTheDocument();
  });

  it('renders contact section', () => {
    render(<About />);
    expect(screen.getByText('联系我们')).toBeInTheDocument();
    expect(screen.getByText(/contact@aiclone.com/)).toBeInTheDocument();
  });
});

import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Home from '@/pages/Website/Home';

describe('Home', () => {
  function renderHome() {
    return render(
      <MemoryRouter>
        <Home />
      </MemoryRouter>,
    );
  }

  it('renders hero title', () => {
    renderHome();
    expect(screen.getByText('最懂你的AI数字分身')).toBeInTheDocument();
  });

  it('renders hero CTA button', () => {
    renderHome();
    expect(screen.getByText('开始体验')).toHaveAttribute('href', '/app/register');
  });

  it('renders all 6 feature cards', () => {
    renderHome();
    expect(screen.getByText('智能对话')).toBeInTheDocument();
    expect(screen.getByText('记忆系统')).toBeInTheDocument();
    expect(screen.getByText('人格画像')).toBeInTheDocument();
    expect(screen.getByText('情感感知')).toBeInTheDocument();
    expect(screen.getByText('知识图谱')).toBeInTheDocument();
    expect(screen.getByText('成长档案')).toBeInTheDocument();
  });

  it('renders 3 steps', () => {
    renderHome();
    expect(screen.getByText('创建账号')).toBeInTheDocument();
    expect(screen.getByText('导入数据建立人格')).toBeInTheDocument();
    expect(screen.getByText('开始对话')).toBeInTheDocument();
  });

  it('renders CTA banner', () => {
    renderHome();
    expect(screen.getByText('准备好了吗？')).toBeInTheDocument();
    expect(screen.getByText('免费注册')).toBeInTheDocument();
  });

  it('renders section title', () => {
    renderHome();
    expect(screen.getByText('核心能力')).toBeInTheDocument();
    expect(screen.getByText('三步开始')).toBeInTheDocument();
  });
});

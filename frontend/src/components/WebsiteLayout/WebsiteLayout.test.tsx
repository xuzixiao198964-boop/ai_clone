import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import WebsiteLayout from '@/components/WebsiteLayout/WebsiteLayout';

describe('WebsiteLayout', () => {
  function renderLayout(initialEntries = ['/']) {
    return render(
      <MemoryRouter initialEntries={initialEntries}>
        <WebsiteLayout />
      </MemoryRouter>,
    );
  }

  it('renders logo', () => {
    renderLayout();
    expect(screen.getByText('AI Clone')).toBeInTheDocument();
  });

  it('renders navigation links', () => {
    renderLayout();
    const homeLinks = screen.getAllByText('首页');
    expect(homeLinks.length).toBeGreaterThanOrEqual(1);
    const featureLinks = screen.getAllByText('功能特色');
    expect(featureLinks.length).toBeGreaterThanOrEqual(1);
    const aboutLinks = screen.getAllByText('关于我们');
    expect(aboutLinks.length).toBeGreaterThanOrEqual(1);
  });

  it('renders CTA buttons', () => {
    renderLayout();
    const loginLinks = screen.getAllByText('登录');
    expect(loginLinks[0]).toHaveAttribute('href', '/app/login');
    expect(screen.getByText('免费体验')).toHaveAttribute('href', '/app/register');
  });

  it('renders footer with copyright', () => {
    renderLayout();
    expect(screen.getByText(/AI Clone. All rights reserved/)).toBeInTheDocument();
  });

  it('renders footer links', () => {
    renderLayout();
    const footerLinks = screen.getAllByText('登录');
    expect(footerLinks.length).toBeGreaterThanOrEqual(1);
  });

  it('highlights active nav link', () => {
    renderLayout(['/features']);
    const featuresLink = screen.getAllByText('功能特色')[0];
    expect(featuresLink.className).toContain('website-nav-link-active');
  });

  it('does not highlight inactive nav link', () => {
    renderLayout(['/']);
    const featuresLink = screen.getAllByText('功能特色')[0];
    expect(featuresLink.className).not.toContain('website-nav-link-active');
  });
});

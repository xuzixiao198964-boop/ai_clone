import { Link, Outlet, useLocation } from 'react-router-dom';

const navLinks = [
  { to: '/', label: '首页' },
  { to: '/features', label: '功能特色' },
  { to: '/about', label: '关于我们' },
];

export default function WebsiteLayout() {
  const location = useLocation();

  return (
    <div className="website-layout">
      <header className="website-header">
        <div className="website-header-inner">
          <Link to="/" className="website-logo">
            AI Clone
          </Link>
          <nav className="website-nav">
            {navLinks.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={`website-nav-link${location.pathname === link.to ? ' website-nav-link-active' : ''}`}
              >
                {link.label}
              </Link>
            ))}
          </nav>
          <div className="website-header-actions">
            <Link to="/app/login" className="btn btn-sm">
              登录
            </Link>
            <Link to="/app/register" className="btn btn-primary btn-sm">
              免费体验
            </Link>
          </div>
        </div>
      </header>

      <main className="website-main">
        <Outlet />
      </main>

      <footer className="website-footer">
        <div className="website-footer-inner">
          <p>&copy; {new Date().getFullYear()} AI Clone. All rights reserved.</p>
          <div className="website-footer-links">
            <Link to="/">首页</Link>
            <Link to="/features">功能特色</Link>
            <Link to="/about">关于我们</Link>
            <Link to="/app/login">登录</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '@/store/auth';

const navItems = [
  { to: '/app/chat', label: '对话' },
  { to: '/app/memories', label: '记忆' },
  { to: '/app/personality', label: '人格' },
  { to: '/app/knowledge', label: '知识库' },
  { to: '/app/emotions', label: '情感' },
  { to: '/app/growth', label: '成长' },
  { to: '/app/ethics', label: '伦理' },
  { to: '/app/data', label: '数据导入' },
  { to: '/app/profile', label: '个人设置' },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const isAdmin = user?.role === 'admin' || user?.role === 'super_admin';

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>AI Clone</h2>
        </div>
        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `nav-link${isActive ? ' nav-link-active' : ''}`
              }
            >
              {item.label}
            </NavLink>
          ))}
          {isAdmin && (
            <NavLink
              to="/admin"
              className={({ isActive }) =>
                `nav-link${isActive ? ' nav-link-active' : ''}`
              }
            >
              管理后台
            </NavLink>
          )}
        </nav>
        <div className="sidebar-footer">
          <span className="user-info">{user?.nickname || user?.username}</span>
          <button className="btn btn-sm" onClick={handleLogout}>
            退出
          </button>
        </div>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}

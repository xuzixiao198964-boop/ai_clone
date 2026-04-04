import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '@/store/auth';

const adminNavItems = [
  { to: '/admin', label: '仪表盘', end: true },
  { to: '/admin/users', label: '用户管理', end: false },
  { to: '/admin/settings', label: '系统配置', end: false },
  { to: '/admin/audit-logs', label: '审计日志', end: false },
];

export default function AdminLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <div className="admin-sidebar-header">
          <h2>AI Clone 管理后台</h2>
        </div>
        <nav className="admin-sidebar-nav">
          {adminNavItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `nav-link${isActive ? ' nav-link-active' : ''}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="admin-sidebar-footer">
          <span className="user-info">{user?.nickname || user?.username}</span>
          <button className="btn btn-sm" onClick={handleLogout}>
            退出
          </button>
        </div>
      </aside>
      <main className="admin-main-content">
        <Outlet />
      </main>
    </div>
  );
}

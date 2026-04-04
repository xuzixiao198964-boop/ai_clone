import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/store/auth';

export default function AdminLogin() {
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, logout, user, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isAuthenticated) {
        logout();
      }
      await login(phone, password);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : '登录失败，请重试';
      setError(msg);
      setLoading(false);
      return;
    }
    setLoading(false);
  };

  if (isAuthenticated && user) {
    if (user.role === 'admin' || user.role === 'super_admin') {
      navigate('/admin', { replace: true });
      return null;
    }
    return (
      <div className="auth-page admin-login-page">
        <div className="auth-card">
          <h1>管理后台</h1>
          <div className="error-message">
            当前账号 ({user.username}) 不是管理员，无法访问管理后台。
          </div>
          <button
            className="btn btn-primary btn-block"
            onClick={() => logout()}
            style={{ marginBottom: 12 }}
          >
            切换账号
          </button>
          <p className="auth-switch">
            <Link to="/">返回首页</Link>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-page admin-login-page">
      <div className="auth-card">
        <h1>管理后台登录</h1>
        {error && <div className="error-message">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="admin-username">用户名</label>
            <input
              id="admin-username"
              type="text"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
              placeholder="请输入管理员用户名"
            />
          </div>
          <div className="form-group">
            <label htmlFor="admin-password">密码</label>
            <input
              id="admin-password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="请输入密码"
            />
          </div>
          <button className="btn btn-primary btn-block" type="submit" disabled={loading}>
            {loading ? '登录中...' : '登录'}
          </button>
        </form>
        <p className="auth-switch">
          <Link to="/">返回首页</Link>
        </p>
      </div>
    </div>
  );
}

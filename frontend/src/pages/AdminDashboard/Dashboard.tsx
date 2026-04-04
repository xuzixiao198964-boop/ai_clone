import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import * as adminApi from '@/api/admin';

interface Stats {
  totalUsers: number;
  activeUsers: number;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats>({
    totalUsers: 0,
    activeUsers: 0,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    setLoading(true);
    try {
      const users = await adminApi.listUsers();
      setStats({
        totalUsers: users.length,
        activeUsers: users.filter((u) => u.status === 'active').length,
      });
    } catch {
      setError('加载统计数据失败');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    { label: '用户总数', value: stats.totalUsers },
    { label: '活跃用户', value: stats.activeUsers },
  ];

  return (
    <div className="page">
      <h1>管理仪表盘</h1>
      {error && <div className="error-message">{error}</div>}
      {loading && <p>加载中...</p>}

      <div className="stat-cards">
        {statCards.map((card) => (
          <div key={card.label} className="stat-card">
            <span className="stat-card-value">{card.value}</span>
            <span className="stat-card-label">{card.label}</span>
          </div>
        ))}
      </div>

      <section className="card" style={{ marginTop: 24 }}>
        <h2>快捷入口</h2>
        <div style={{ display: 'flex', gap: 12, marginTop: 12 }}>
          <Link to="/admin/users" className="btn btn-primary">
            用户管理
          </Link>
          <Link to="/admin/settings" className="btn btn-primary">
            系统配置
          </Link>
          <Link to="/admin/audit-logs" className="btn btn-primary">
            审计日志
          </Link>
        </div>
      </section>
    </div>
  );
}

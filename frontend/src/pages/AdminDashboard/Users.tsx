import { useState, useEffect, useMemo } from 'react';
import * as adminApi from '@/api/admin';
import type { User } from '@/types';

export default function Users() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');

  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    setLoading(true);
    try {
      const list = await adminApi.listUsers();
      setUsers(list);
    } catch {
      setError('加载用户列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleToggleStatus = async (userId: number, currentStatus: string) => {
    const newStatus = currentStatus === 'active' ? 'disabled' : 'active';
    setError('');
    try {
      const updated = await adminApi.toggleUserStatus(userId, newStatus);
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
    } catch {
      setError('操作失败');
    }
  };

  const filteredUsers = useMemo(() => {
    if (!search.trim()) return users;
    const q = search.toLowerCase();
    return users.filter(
      (u) =>
        u.username.toLowerCase().includes(q) ||
        u.nickname.toLowerCase().includes(q) ||
        u.role.toLowerCase().includes(q),
    );
  }, [users, search]);

  return (
    <div className="page">
      <h1>用户管理</h1>
      {error && <div className="error-message">{error}</div>}

      <div className="search-bar">
        <input
          type="text"
          placeholder="搜索用户名、昵称或角色..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {loading && <p>加载中...</p>}

      <section className="card">
        <table className="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>昵称</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {filteredUsers.map((u) => (
              <tr key={u.id}>
                <td>{u.id}</td>
                <td>{u.username}</td>
                <td>{u.nickname}</td>
                <td>{u.email || '-'}</td>
                <td>{u.role}</td>
                <td>
                  <span className={`status-badge status-${u.status}`}>
                    {u.status === 'active' ? '正常' : '禁用'}
                  </span>
                </td>
                <td>{new Date(u.created_at).toLocaleString()}</td>
                <td>
                  <button
                    className={`btn btn-sm ${u.status === 'active' ? 'btn-danger' : 'btn-primary'}`}
                    onClick={() => handleToggleStatus(u.id, u.status)}
                  >
                    {u.status === 'active' ? '禁用' : '启用'}
                  </button>
                </td>
              </tr>
            ))}
            {filteredUsers.length === 0 && !loading && (
              <tr>
                <td colSpan={8}>暂无用户</td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

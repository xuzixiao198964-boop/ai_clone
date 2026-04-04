import { useState, useEffect } from 'react';
import * as userApi from '@/api/user';
import { useAuth } from '@/store/auth';
import type { User } from '@/types';

export default function Profile() {
  const { user: authUser, loadUser } = useAuth();
  const [profile, setProfile] = useState<User | null>(null);
  const [nickname, setNickname] = useState('');
  const [email, setEmail] = useState('');
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const p = await userApi.getProfile();
      setProfile(p);
      setNickname(p.nickname || '');
      setEmail(p.email || '');
    } catch {
      setError('加载个人信息失败');
    }
  };

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);
    try {
      const updated = await userApi.updateProfile({ nickname, email });
      setProfile(updated);
      await loadUser();
      setSuccess('更新成功');
    } catch {
      setError('更新失败');
    } finally {
      setLoading(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);
    try {
      await userApi.changePassword(oldPassword, newPassword);
      setOldPassword('');
      setNewPassword('');
      setSuccess('密码修改成功');
    } catch {
      setError('密码修改失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>个人设置</h1>
      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      {profile && (
        <section className="card">
          <h2>基本信息</h2>
          <p>用户名: {profile.username}</p>
          <p>角色: {profile.role}</p>
          <p>注册时间: {new Date(profile.created_at).toLocaleString()}</p>
        </section>
      )}

      <section className="card">
        <h2>编辑资料</h2>
        <form onSubmit={handleUpdateProfile}>
          <div className="form-group">
            <label htmlFor="edit-nickname">昵称</label>
            <input
              id="edit-nickname"
              type="text"
              value={nickname}
              onChange={(e) => setNickname(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="edit-email">邮箱</label>
            <input
              id="edit-email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={loading}>
            保存
          </button>
        </form>
      </section>

      <section className="card">
        <h2>修改密码</h2>
        <form onSubmit={handleChangePassword}>
          <div className="form-group">
            <label htmlFor="old-pwd">当前密码</label>
            <input
              id="old-pwd"
              type="password"
              value={oldPassword}
              onChange={(e) => setOldPassword(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="new-pwd">新密码</label>
            <input
              id="new-pwd"
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={loading}>
            修改密码
          </button>
        </form>
      </section>
    </div>
  );
}

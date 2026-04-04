import { useState, useEffect } from 'react';
import * as ethicsApi from '@/api/ethics';
import type { DigitalWill, Heir } from '@/types';

export default function Ethics() {
  const [will, setWill] = useState<DigitalWill | null>(null);
  const [heirs, setHeirs] = useState<Heir[]>([]);
  const [willForm, setWillForm] = useState({
    action: 'archive',
    trigger_type: 'inactivity',
    trigger_days: 365,
    is_active: false,
    legal_notice_accepted: false,
  });
  const [heirForm, setHeirForm] = useState({
    name: '',
    contact: '',
    access_level: 'read',
    priority: 1,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [w, h] = await Promise.all([
        ethicsApi.getWill(),
        ethicsApi.listHeirs(),
      ]);
      if (w) {
        setWill(w);
        setWillForm({
          action: w.action,
          trigger_type: w.trigger_type,
          trigger_days: w.trigger_days,
          is_active: w.is_active,
          legal_notice_accepted: w.legal_notice_accepted,
        });
      }
      setHeirs(h);
    } catch {
      setError('加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSaveWill = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      const updated = await ethicsApi.updateWill(willForm);
      setWill(updated);
      setSuccess('遗嘱设置已保存');
    } catch {
      setError('保存失败');
    }
  };

  const handleAddHeir = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const h = await ethicsApi.addHeir(heirForm);
      setHeirs((prev) => [...prev, h]);
      setHeirForm({ name: '', contact: '', access_level: 'read', priority: 1 });
    } catch {
      setError('添加继承人失败');
    }
  };

  const handleRemoveHeir = async (id: number) => {
    try {
      await ethicsApi.removeHeir(id);
      setHeirs((prev) => prev.filter((h) => h.id !== id));
    } catch {
      setError('删除失败');
    }
  };

  return (
    <div className="page">
      <h1>伦理与数字遗嘱</h1>
      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}
      {loading && <p>加载中...</p>}

      <section className="card">
        <h2>数字遗嘱设置</h2>
        <form onSubmit={handleSaveWill}>
          <div className="form-group">
            <label htmlFor="will-action">处置方式</label>
            <select
              id="will-action"
              value={willForm.action}
              onChange={(e) => setWillForm({ ...willForm, action: e.target.value })}
            >
              <option value="archive">归档</option>
              <option value="delete">删除</option>
              <option value="transfer">转移</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="will-trigger">触发类型</label>
            <select
              id="will-trigger"
              value={willForm.trigger_type}
              onChange={(e) => setWillForm({ ...willForm, trigger_type: e.target.value })}
            >
              <option value="inactivity">不活跃</option>
              <option value="manual">手动</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="will-days">触发天数</label>
            <input
              id="will-days"
              type="number"
              min={1}
              value={willForm.trigger_days}
              onChange={(e) => setWillForm({ ...willForm, trigger_days: Number(e.target.value) })}
            />
          </div>
          <div className="form-group">
            <label>
              <input
                type="checkbox"
                checked={willForm.is_active}
                onChange={(e) => setWillForm({ ...willForm, is_active: e.target.checked })}
              />
              启用遗嘱
            </label>
          </div>
          <div className="form-group">
            <label>
              <input
                type="checkbox"
                checked={willForm.legal_notice_accepted}
                onChange={(e) => setWillForm({ ...willForm, legal_notice_accepted: e.target.checked })}
              />
              我已阅读并接受法律声明
            </label>
          </div>
          <button className="btn btn-primary" type="submit">保存设置</button>
        </form>
      </section>

      <section className="card">
        <h2>数字继承人</h2>
        <form className="inline-form" onSubmit={handleAddHeir}>
          <div className="form-group">
            <label htmlFor="heir-name">姓名</label>
            <input
              id="heir-name"
              type="text"
              value={heirForm.name}
              onChange={(e) => setHeirForm({ ...heirForm, name: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="heir-contact">联系方式</label>
            <input
              id="heir-contact"
              type="text"
              value={heirForm.contact}
              onChange={(e) => setHeirForm({ ...heirForm, contact: e.target.value })}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="heir-level">权限</label>
            <select
              id="heir-level"
              value={heirForm.access_level}
              onChange={(e) => setHeirForm({ ...heirForm, access_level: e.target.value })}
            >
              <option value="read">只读</option>
              <option value="write">读写</option>
              <option value="admin">管理</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="heir-priority">优先级</label>
            <input
              id="heir-priority"
              type="number"
              min={1}
              value={heirForm.priority}
              onChange={(e) => setHeirForm({ ...heirForm, priority: Number(e.target.value) })}
            />
          </div>
          <button className="btn btn-primary" type="submit">添加</button>
        </form>
        <table className="table">
          <thead>
            <tr>
              <th>姓名</th>
              <th>联系方式</th>
              <th>权限</th>
              <th>优先级</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {heirs.map((h) => (
              <tr key={h.id}>
                <td>{h.name}</td>
                <td>{h.contact}</td>
                <td>{h.access_level}</td>
                <td>{h.priority}</td>
                <td>
                  <button className="btn btn-danger btn-sm" onClick={() => handleRemoveHeir(h.id)}>
                    删除
                  </button>
                </td>
              </tr>
            ))}
            {heirs.length === 0 && (
              <tr><td colSpan={5}>暂无继承人</td></tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

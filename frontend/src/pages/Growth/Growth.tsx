import { useState, useEffect } from 'react';
import * as growthApi from '@/api/growth';
import type { GrowthSnapshot, TimeCapsule } from '@/types';

export default function Growth() {
  const [snapshots, setSnapshots] = useState<GrowthSnapshot[]>([]);
  const [capsules, setCapsules] = useState<TimeCapsule[]>([]);
  const [snapshotLabel, setSnapshotLabel] = useState('');
  const [capsuleForm, setCapsuleForm] = useState({
    content: '',
    capsule_type: 'message',
    target_person: '',
    unlock_date: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [s, c] = await Promise.all([
        growthApi.listSnapshots(),
        growthApi.listCapsules(),
      ]);
      setSnapshots(s);
      setCapsules(c);
    } catch {
      setError('加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateSnapshot = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!snapshotLabel.trim()) return;
    setError('');
    try {
      const snap = await growthApi.createSnapshot(snapshotLabel.trim());
      setSnapshots((prev) => [snap, ...prev]);
      setSnapshotLabel('');
    } catch {
      setError('创建快照失败');
    }
  };

  const handleCreateCapsule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!capsuleForm.content.trim()) return;
    setError('');
    try {
      const cap = await growthApi.createCapsule(capsuleForm);
      setCapsules((prev) => [cap, ...prev]);
      setCapsuleForm({ content: '', capsule_type: 'message', target_person: '', unlock_date: '' });
    } catch {
      setError('创建时间胶囊失败');
    }
  };

  return (
    <div className="page">
      <h1>成长档案</h1>
      {error && <div className="error-message">{error}</div>}
      {loading && <p>加载中...</p>}

      <section className="card">
        <h2>成长快照</h2>
        <form className="inline-form" onSubmit={handleCreateSnapshot}>
          <div className="form-group">
            <label htmlFor="snap-label">标签</label>
            <input
              id="snap-label"
              type="text"
              value={snapshotLabel}
              onChange={(e) => setSnapshotLabel(e.target.value)}
              required
              placeholder="例: 2026年春"
            />
          </div>
          <button className="btn btn-primary" type="submit">创建快照</button>
        </form>
        <table className="table">
          <thead>
            <tr>
              <th>标签</th>
              <th>记忆数</th>
              <th>知识数</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            {snapshots.map((s) => (
              <tr key={s.id}>
                <td>{s.label}</td>
                <td>{s.memory_count}</td>
                <td>{s.knowledge_count}</td>
                <td>{new Date(s.created_at).toLocaleString()}</td>
              </tr>
            ))}
            {snapshots.length === 0 && (
              <tr><td colSpan={4}>暂无快照</td></tr>
            )}
          </tbody>
        </table>
      </section>

      <section className="card">
        <h2>时间胶囊</h2>
        <form className="inline-form" onSubmit={handleCreateCapsule}>
          <div className="form-group">
            <label htmlFor="cap-content">内容</label>
            <textarea
              id="cap-content"
              value={capsuleForm.content}
              onChange={(e) => setCapsuleForm({ ...capsuleForm, content: e.target.value })}
              required
              rows={3}
            />
          </div>
          <div className="form-group">
            <label htmlFor="cap-type">类型</label>
            <select
              id="cap-type"
              value={capsuleForm.capsule_type}
              onChange={(e) => setCapsuleForm({ ...capsuleForm, capsule_type: e.target.value })}
            >
              <option value="message">消息</option>
              <option value="letter">信件</option>
              <option value="wish">心愿</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="cap-target">目标人</label>
            <input
              id="cap-target"
              type="text"
              value={capsuleForm.target_person}
              onChange={(e) => setCapsuleForm({ ...capsuleForm, target_person: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label htmlFor="cap-date">解锁日期</label>
            <input
              id="cap-date"
              type="date"
              value={capsuleForm.unlock_date}
              onChange={(e) => setCapsuleForm({ ...capsuleForm, unlock_date: e.target.value })}
              required
            />
          </div>
          <button className="btn btn-primary" type="submit">创建胶囊</button>
        </form>
        <table className="table">
          <thead>
            <tr>
              <th>内容</th>
              <th>类型</th>
              <th>目标</th>
              <th>解锁日期</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            {capsules.map((c) => (
              <tr key={c.id}>
                <td>{c.content.substring(0, 50)}{c.content.length > 50 ? '...' : ''}</td>
                <td>{c.capsule_type}</td>
                <td>{c.target_person}</td>
                <td>{c.unlock_date}</td>
                <td>{c.is_unlocked ? '已解锁' : '未解锁'}</td>
              </tr>
            ))}
            {capsules.length === 0 && (
              <tr><td colSpan={5}>暂无胶囊</td></tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

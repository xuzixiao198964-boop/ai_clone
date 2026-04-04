import { useState, useEffect } from 'react';
import * as adminApi from '@/api/admin';
import type { AuditLog } from '@/types';

export default function AuditLogs() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadLogs();
  }, []);

  const loadLogs = async () => {
    setLoading(true);
    try {
      const list = await adminApi.listAuditLogs(0, 100);
      setLogs(list);
    } catch {
      setError('加载审计日志失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>审计日志</h1>
      {error && <div className="error-message">{error}</div>}
      {loading && <p>加载中...</p>}

      <section className="card">
        <table className="table">
          <thead>
            <tr>
              <th>操作</th>
              <th>资源类型</th>
              <th>资源ID</th>
              <th>用户ID</th>
              <th>IP地址</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>{log.action}</td>
                <td>{log.resource_type}</td>
                <td>{log.resource_id || '-'}</td>
                <td>{log.user_id || '-'}</td>
                <td>{log.ip_address || '-'}</td>
                <td>{new Date(log.created_at).toLocaleString()}</td>
              </tr>
            ))}
            {logs.length === 0 && !loading && (
              <tr>
                <td colSpan={6}>暂无审计日志</td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

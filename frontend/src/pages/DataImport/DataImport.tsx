import { useState, useEffect, useRef } from 'react';
import * as dataApi from '@/api/data';
import type { DataImport as DataImportType } from '@/types';

export default function DataImport() {
  const [imports, setImports] = useState<DataImportType[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    loadImports();
  }, []);

  const loadImports = async () => {
    setLoading(true);
    try {
      const list = await dataApi.listImports();
      setImports(list);
    } catch {
      setError('加载导入记录失败');
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async () => {
    const file = fileInputRef.current?.files?.[0];
    if (!file) return;
    setError('');
    setUploading(true);
    try {
      const record = await dataApi.uploadFile(file);
      setImports((prev) => [record, ...prev]);
      if (fileInputRef.current) fileInputRef.current.value = '';
    } catch {
      setError('上传失败');
    } finally {
      setUploading(false);
    }
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="page">
      <h1>数据导入</h1>
      {error && <div className="error-message">{error}</div>}

      <section className="card">
        <h2>上传文件</h2>
        <div className="upload-area">
          <input type="file" ref={fileInputRef} />
          <button
            className="btn btn-primary"
            onClick={handleUpload}
            disabled={uploading}
          >
            {uploading ? '上传中...' : '上传'}
          </button>
        </div>
      </section>

      <section className="card">
        <h2>导入记录</h2>
        {loading && <p>加载中...</p>}
        <table className="table">
          <thead>
            <tr>
              <th>文件名</th>
              <th>类型</th>
              <th>大小</th>
              <th>状态</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            {imports.map((item) => (
              <tr key={item.id}>
                <td>{item.file_name}</td>
                <td>{item.file_type}</td>
                <td>{formatSize(item.file_size)}</td>
                <td>
                  <span className={`status-badge status-${item.status}`}>
                    {item.status}
                  </span>
                </td>
                <td>{new Date(item.created_at).toLocaleString()}</td>
              </tr>
            ))}
            {imports.length === 0 && !loading && (
              <tr><td colSpan={5}>暂无导入记录</td></tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

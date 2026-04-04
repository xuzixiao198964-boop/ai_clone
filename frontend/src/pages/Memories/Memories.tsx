import { useState, useEffect } from 'react';
import * as memoryApi from '@/api/memory';
import MemoryCard from '@/components/MemoryCard/MemoryCard';
import type { Memory } from '@/types';

export default function Memories() {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [formType, setFormType] = useState('episodic');
  const [formContent, setFormContent] = useState('');
  const [formImportance, setFormImportance] = useState(5);

  useEffect(() => {
    loadMemories();
  }, []);

  const loadMemories = async () => {
    setLoading(true);
    try {
      const list = await memoryApi.listMemories();
      setMemories(list);
    } catch {
      setError('加载记忆失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      loadMemories();
      return;
    }
    setLoading(true);
    setError('');
    try {
      const results = await memoryApi.searchMemories(searchQuery.trim());
      setMemories(results);
    } catch {
      setError('搜索失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formContent.trim()) return;
    setError('');
    try {
      const mem = await memoryApi.createMemory({
        memory_type: formType,
        content: formContent.trim(),
        importance: formImportance,
      });
      setMemories((prev) => [mem, ...prev]);
      setFormContent('');
      setFormImportance(5);
    } catch {
      setError('创建记忆失败');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await memoryApi.deleteMemory(id);
      setMemories((prev) => prev.filter((m) => m.id !== id));
    } catch {
      setError('删除记忆失败');
    }
  };

  return (
    <div className="page">
      <h1>记忆管理</h1>
      {error && <div className="error-message">{error}</div>}

      <form className="search-bar" onSubmit={handleSearch}>
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="搜索记忆..."
        />
        <button className="btn" type="submit">搜索</button>
      </form>

      <section className="card">
        <h2>添加记忆</h2>
        <form className="inline-form" onSubmit={handleCreate}>
          <div className="form-group">
            <label htmlFor="mem-type">类型</label>
            <select id="mem-type" value={formType} onChange={(e) => setFormType(e.target.value)}>
              <option value="episodic">情景记忆</option>
              <option value="semantic">语义记忆</option>
              <option value="emotional">情感记忆</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="mem-content">内容</label>
            <textarea
              id="mem-content"
              value={formContent}
              onChange={(e) => setFormContent(e.target.value)}
              required
              rows={3}
            />
          </div>
          <div className="form-group">
            <label htmlFor="mem-importance">重要度 ({formImportance})</label>
            <input
              id="mem-importance"
              type="range"
              min={1}
              max={10}
              value={formImportance}
              onChange={(e) => setFormImportance(Number(e.target.value))}
            />
          </div>
          <button className="btn btn-primary" type="submit">添加</button>
        </form>
      </section>

      <section className="memory-list">
        {loading && <p>加载中...</p>}
        {!loading && memories.length === 0 && <p>暂无记忆</p>}
        {memories.map((m) => (
          <MemoryCard key={m.id} memory={m} onDelete={handleDelete} />
        ))}
      </section>
    </div>
  );
}

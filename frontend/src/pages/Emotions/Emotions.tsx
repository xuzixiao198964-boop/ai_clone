import { useState, useEffect } from 'react';
import * as emotionApi from '@/api/emotion';
import type { EmotionResult, EmotionRecord } from '@/types';

export default function Emotions() {
  const [text, setText] = useState('');
  const [result, setResult] = useState<EmotionResult | null>(null);
  const [trend, setTrend] = useState<EmotionRecord[]>([]);
  const [days, setDays] = useState(7);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadTrend();
  }, [days]);

  const loadTrend = async () => {
    try {
      const data = await emotionApi.getTrend(days);
      setTrend(data);
    } catch {
      setError('加载情感趋势失败');
    }
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    setError('');
    setLoading(true);
    try {
      const r = await emotionApi.analyzeText(text.trim());
      setResult(r);
    } catch {
      setError('分析失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>情感分析</h1>
      {error && <div className="error-message">{error}</div>}

      <section className="card">
        <h2>文本分析</h2>
        <form onSubmit={handleAnalyze}>
          <div className="form-group">
            <label htmlFor="emotion-text">输入文本</label>
            <textarea
              id="emotion-text"
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={4}
              required
              placeholder="输入要分析的文本..."
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? '分析中...' : '分析'}
          </button>
        </form>
        {result && (
          <div className="emotion-result">
            <h3>分析结果</h3>
            <p>情感类型: <strong>{result.emotion_type}</strong></p>
            <p>强度: {result.intensity}</p>
            <p>置信度: {(result.confidence * 100).toFixed(1)}%</p>
            <p>触发因素: {result.trigger}</p>
          </div>
        )}
      </section>

      <section className="card">
        <h2>
          情感趋势
          <select
            className="inline-select"
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
          >
            <option value={7}>近7天</option>
            <option value={14}>近14天</option>
            <option value={30}>近30天</option>
          </select>
        </h2>
        <table className="table">
          <thead>
            <tr>
              <th>时间</th>
              <th>情感</th>
              <th>强度</th>
              <th>置信度</th>
              <th>触发因素</th>
            </tr>
          </thead>
          <tbody>
            {trend.map((r) => (
              <tr key={r.id}>
                <td>{new Date(r.created_at).toLocaleString()}</td>
                <td>{r.emotion_type}</td>
                <td>{r.intensity}</td>
                <td>{(r.confidence * 100).toFixed(1)}%</td>
                <td>{r.trigger}</td>
              </tr>
            ))}
            {trend.length === 0 && (
              <tr><td colSpan={5}>暂无数据</td></tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

import { useState, useEffect } from 'react';
import * as personalityApi from '@/api/personality';
import type { PersonalityProfile, PersonalityScene } from '@/types';

const testQuestions = [
  '你更喜欢独处还是社交？',
  '你做决定时更依赖逻辑还是直觉？',
  '你更注重计划还是随性？',
  '你更关注细节还是大局？',
  '你更倾向于冒险还是稳妥？',
];

export default function Personality() {
  const [profile, setProfile] = useState<PersonalityProfile | null>(null);
  const [scenes, setScenes] = useState<PersonalityScene[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>(() =>
    Object.fromEntries(testQuestions.map((_, i) => [`q${i + 1}`, 5])),
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [p, s] = await Promise.allSettled([
        personalityApi.getProfile(),
        personalityApi.listScenes(),
      ]);
      if (p.status === 'fulfilled') setProfile(p.value);
      if (s.status === 'fulfilled') setScenes(s.value);
    } catch {
      setError('加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSlider = (key: string, value: number) => {
    setAnswers((prev) => ({ ...prev, [key]: value }));
  };

  const handleSubmitTest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const result = await personalityApi.submitTest(answers);
      setProfile(result);
    } catch {
      setError('提交测试失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h1>人格画像</h1>
      {error && <div className="error-message">{error}</div>}

      {profile && (
        <section className="card">
          <h2>当前画像 (v{profile.version})</h2>
          <div className="tag-list">
            {profile.core_tags.map((tag) => (
              <span key={tag} className="tag">{tag}</span>
            ))}
          </div>
          {profile.taboos.length > 0 && (
            <div className="tag-list">
              <strong>禁忌: </strong>
              {profile.taboos.map((t) => (
                <span key={t} className="tag tag-danger">{t}</span>
              ))}
            </div>
          )}
        </section>
      )}

      <section className="card">
        <h2>人格测试</h2>
        <form onSubmit={handleSubmitTest}>
          {testQuestions.map((q, i) => {
            const key = `q${i + 1}`;
            return (
              <div className="form-group" key={key}>
                <label htmlFor={key}>
                  {q} ({answers[key]})
                </label>
                <input
                  id={key}
                  type="range"
                  min={1}
                  max={10}
                  value={answers[key]}
                  onChange={(e) => handleSlider(key, Number(e.target.value))}
                />
              </div>
            );
          })}
          <button className="btn btn-primary" type="submit" disabled={loading}>
            提交测试
          </button>
        </form>
      </section>

      {scenes.length > 0 && (
        <section className="card">
          <h2>场景配置</h2>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>场景名</th>
              </tr>
            </thead>
            <tbody>
              {scenes.map((s) => (
                <tr key={s.id}>
                  <td>{s.id}</td>
                  <td>{s.scene_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}

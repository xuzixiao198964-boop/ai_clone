import { useState, useEffect } from 'react';
import * as adminApi from '@/api/admin';
import type { SystemConfig } from '@/types';

const CATEGORY_LABELS: Record<string, string> = {
  llm: '大语言模型 (LLM) 配置',
  system: '系统设置',
  sms: '短信服务配置',
  storage: '对象存储配置',
};

const CATEGORY_ORDER = ['llm', 'system', 'sms', 'storage'];

export default function SystemSettings() {
  const [configs, setConfigs] = useState<SystemConfig[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [editedValues, setEditedValues] = useState<Record<string, string>>({});
  const [visibleSecrets, setVisibleSecrets] = useState<Record<string, boolean>>({});
  const [savingCategory, setSavingCategory] = useState<string | null>(null);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    setLoading(true);
    try {
      const list = await adminApi.getSettings();
      setConfigs(list);
      const initial: Record<string, string> = {};
      list.forEach((c) => { initial[c.key] = c.value; });
      setEditedValues(initial);
    } catch {
      setError('加载系统配置失败');
    } finally {
      setLoading(false);
    }
  };

  const grouped = CATEGORY_ORDER
    .map((cat) => ({
      category: cat,
      /* v8 ignore next -- CATEGORY_ORDER keys always exist in CATEGORY_LABELS */
      label: CATEGORY_LABELS[cat] || cat,
      items: configs
        .filter((c) => c.category === cat)
        .sort((a, b) => a.sort_order - b.sort_order),
    }))
    .filter((g) => g.items.length > 0);

  const handleChange = (key: string, value: string) => {
    setEditedValues((prev) => ({ ...prev, [key]: value }));
  };

  const toggleSecret = (key: string) => {
    setVisibleSecrets((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleSave = async (category: string) => {
    setError('');
    setSuccess('');
    setSavingCategory(category);
    const items = configs
      .filter((c) => c.category === category && editedValues[c.key] !== c.value)
      .map((c) => ({ key: c.key, value: editedValues[c.key] }));

    if (items.length === 0) {
      setSuccess('没有需要保存的更改');
      setSavingCategory(null);
      return;
    }

    try {
      const updated = await adminApi.updateSettings(items);
      setConfigs((prev) => {
        const map = new Map(updated.map((u) => [u.key, u]));
        return prev.map((c) => map.get(c.key) ?? c);
      });
      const newValues = { ...editedValues };
      updated.forEach((u) => { newValues[u.key] = u.value; });
      setEditedValues(newValues);
      if (category === 'llm') {
        setSuccess('LLM配置已保存。LLM配置更改将在下次对话请求时生效');
      } else {
        setSuccess('配置已保存');
      }
    } catch {
      setError('保存配置失败');
    } finally {
      setSavingCategory(null);
    }
  };

  return (
    <div className="page">
      <h1>系统配置</h1>
      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}
      {loading && <p>加载中...</p>}

      {grouped.map((group) => (
        <section key={group.category} className="card settings-category">
          <h2>{group.label}</h2>
          {group.items.map((item) => (
            <div key={item.key} className="config-item">
              <label htmlFor={`config-${item.key}`}>{item.label}</label>
              <div className="input-group">
                <input
                  id={`config-${item.key}`}
                  type={item.is_secret && !visibleSecrets[item.key] ? 'password' : 'text'}
                  /* v8 ignore next -- editedValues always populated after load */
                  value={editedValues[item.key] ?? item.value}
                  onChange={(e) => handleChange(item.key, e.target.value)}
                />
                {item.is_secret && (
                  <button
                    type="button"
                    className="toggle-secret-btn"
                    onClick={() => toggleSecret(item.key)}
                    aria-label={visibleSecrets[item.key] ? '隐藏' : '显示'}
                  >
                    {visibleSecrets[item.key] ? '🙈' : '👁'}
                  </button>
                )}
              </div>
              {item.description && (
                <div className="config-description">{item.description}</div>
              )}
            </div>
          ))}
          <button
            className="btn btn-primary"
            disabled={savingCategory === group.category}
            onClick={() => handleSave(group.category)}
          >
            {savingCategory === group.category ? '保存中...' : '保存设置'}
          </button>
        </section>
      ))}
    </div>
  );
}

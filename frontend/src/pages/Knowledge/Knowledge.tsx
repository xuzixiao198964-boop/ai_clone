import { useState, useEffect } from 'react';
import * as knowledgeApi from '@/api/knowledge';
import type {
  KnowledgePerson,
  KnowledgeEvent,
  KnowledgePreference,
  KnowledgeOpinion,
} from '@/types';

type TabKey = 'persons' | 'events' | 'preferences' | 'opinions';

export default function Knowledge() {
  const [activeTab, setActiveTab] = useState<TabKey>('persons');
  const [persons, setPersons] = useState<KnowledgePerson[]>([]);
  const [events, setEvents] = useState<KnowledgeEvent[]>([]);
  const [preferences, setPreferences] = useState<KnowledgePreference[]>([]);
  const [opinions, setOpinions] = useState<KnowledgeOpinion[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const [personForm, setPersonForm] = useState({ name: '', relation_type: '', closeness: 5, description: '' });
  const [eventForm, setEventForm] = useState({ title: '', event_date: '', category: '', description: '', significance: 5 });
  const [prefForm, setPrefForm] = useState({ category: '', item: '', attitude: '', reason: '' });
  const [opinionForm, setOpinionForm] = useState({ topic: '', domain: '', stance: '', arguments: '' });

  useEffect(() => {
    loadTab(activeTab);
  }, [activeTab]);

  const loadTab = async (tab: TabKey) => {
    setLoading(true);
    setError('');
    try {
      switch (tab) {
        case 'persons': setPersons(await knowledgeApi.listPersons()); break;
        case 'events': setEvents(await knowledgeApi.listEvents()); break;
        case 'preferences': setPreferences(await knowledgeApi.listPreferences()); break;
        case 'opinions': setOpinions(await knowledgeApi.listOpinions()); break;
      }
    } catch {
      setError('加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePerson = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const p = await knowledgeApi.createPerson(personForm);
      setPersons((prev) => [p, ...prev]);
      setPersonForm({ name: '', relation_type: '', closeness: 5, description: '' });
    } catch { setError('创建失败'); }
  };

  const handleDeletePerson = async (id: number) => {
    try {
      await knowledgeApi.deletePerson(id);
      setPersons((prev) => prev.filter((p) => p.id !== id));
    } catch { setError('删除失败'); }
  };

  const handleCreateEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const ev = await knowledgeApi.createEvent(eventForm);
      setEvents((prev) => [ev, ...prev]);
      setEventForm({ title: '', event_date: '', category: '', description: '', significance: 5 });
    } catch { setError('创建失败'); }
  };

  const handleCreatePreference = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const pref = await knowledgeApi.createPreference(prefForm);
      setPreferences((prev) => [pref, ...prev]);
      setPrefForm({ category: '', item: '', attitude: '', reason: '' });
    } catch { setError('创建失败'); }
  };

  const handleCreateOpinion = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const op = await knowledgeApi.createOpinion({
        ...opinionForm,
        arguments: opinionForm.arguments.split(',').map((s) => s.trim()).filter(Boolean),
      });
      setOpinions((prev) => [op, ...prev]);
      setOpinionForm({ topic: '', domain: '', stance: '', arguments: '' });
    } catch { setError('创建失败'); }
  };

  const tabs: { key: TabKey; label: string }[] = [
    { key: 'persons', label: '人物' },
    { key: 'events', label: '事件' },
    { key: 'preferences', label: '偏好' },
    { key: 'opinions', label: '观点' },
  ];

  return (
    <div className="page">
      <h1>知识库</h1>
      {error && <div className="error-message">{error}</div>}

      <div className="tabs">
        {tabs.map((t) => (
          <button
            key={t.key}
            className={`tab-btn${activeTab === t.key ? ' tab-btn-active' : ''}`}
            onClick={() => setActiveTab(t.key)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading && <p>加载中...</p>}

      {activeTab === 'persons' && (
        <section>
          <form className="inline-form card" onSubmit={handleCreatePerson}>
            <div className="form-group">
              <label htmlFor="p-name">姓名</label>
              <input id="p-name" value={personForm.name} onChange={(e) => setPersonForm({ ...personForm, name: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="p-rel">关系</label>
              <input id="p-rel" value={personForm.relation_type} onChange={(e) => setPersonForm({ ...personForm, relation_type: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="p-close">亲密度 ({personForm.closeness})</label>
              <input id="p-close" type="range" min={1} max={10} value={personForm.closeness} onChange={(e) => setPersonForm({ ...personForm, closeness: Number(e.target.value) })} />
            </div>
            <div className="form-group">
              <label htmlFor="p-desc">描述</label>
              <textarea id="p-desc" value={personForm.description} onChange={(e) => setPersonForm({ ...personForm, description: e.target.value })} rows={2} />
            </div>
            <button className="btn btn-primary" type="submit">添加</button>
          </form>
          <table className="table">
            <thead><tr><th>姓名</th><th>关系</th><th>亲密度</th><th>操作</th></tr></thead>
            <tbody>
              {persons.map((p) => (
                <tr key={p.id}>
                  <td>{p.name}</td>
                  <td>{p.relation_type}</td>
                  <td>{p.closeness}</td>
                  <td><button className="btn btn-danger btn-sm" onClick={() => handleDeletePerson(p.id)}>删除</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {activeTab === 'events' && (
        <section>
          <form className="inline-form card" onSubmit={handleCreateEvent}>
            <div className="form-group">
              <label htmlFor="e-title">标题</label>
              <input id="e-title" value={eventForm.title} onChange={(e) => setEventForm({ ...eventForm, title: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="e-date">日期</label>
              <input id="e-date" type="date" value={eventForm.event_date} onChange={(e) => setEventForm({ ...eventForm, event_date: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="e-cat">类别</label>
              <input id="e-cat" value={eventForm.category} onChange={(e) => setEventForm({ ...eventForm, category: e.target.value })} />
            </div>
            <div className="form-group">
              <label htmlFor="e-desc">描述</label>
              <textarea id="e-desc" value={eventForm.description} onChange={(e) => setEventForm({ ...eventForm, description: e.target.value })} rows={2} />
            </div>
            <div className="form-group">
              <label htmlFor="e-sig">重要性 ({eventForm.significance})</label>
              <input id="e-sig" type="range" min={1} max={10} value={eventForm.significance} onChange={(e) => setEventForm({ ...eventForm, significance: Number(e.target.value) })} />
            </div>
            <button className="btn btn-primary" type="submit">添加</button>
          </form>
          <table className="table">
            <thead><tr><th>标题</th><th>日期</th><th>类别</th><th>重要性</th></tr></thead>
            <tbody>
              {events.map((ev) => (
                <tr key={ev.id}>
                  <td>{ev.title}</td>
                  <td>{ev.event_date}</td>
                  <td>{ev.category}</td>
                  <td>{ev.significance}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {activeTab === 'preferences' && (
        <section>
          <form className="inline-form card" onSubmit={handleCreatePreference}>
            <div className="form-group">
              <label htmlFor="pf-cat">类别</label>
              <input id="pf-cat" value={prefForm.category} onChange={(e) => setPrefForm({ ...prefForm, category: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="pf-item">项目</label>
              <input id="pf-item" value={prefForm.item} onChange={(e) => setPrefForm({ ...prefForm, item: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="pf-att">态度</label>
              <input id="pf-att" value={prefForm.attitude} onChange={(e) => setPrefForm({ ...prefForm, attitude: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="pf-reason">原因</label>
              <textarea id="pf-reason" value={prefForm.reason} onChange={(e) => setPrefForm({ ...prefForm, reason: e.target.value })} rows={2} />
            </div>
            <button className="btn btn-primary" type="submit">添加</button>
          </form>
          <table className="table">
            <thead><tr><th>类别</th><th>项目</th><th>态度</th><th>原因</th></tr></thead>
            <tbody>
              {preferences.map((pf) => (
                <tr key={pf.id}>
                  <td>{pf.category}</td>
                  <td>{pf.item}</td>
                  <td>{pf.attitude}</td>
                  <td>{pf.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {activeTab === 'opinions' && (
        <section>
          <form className="inline-form card" onSubmit={handleCreateOpinion}>
            <div className="form-group">
              <label htmlFor="op-topic">话题</label>
              <input id="op-topic" value={opinionForm.topic} onChange={(e) => setOpinionForm({ ...opinionForm, topic: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="op-domain">领域</label>
              <input id="op-domain" value={opinionForm.domain} onChange={(e) => setOpinionForm({ ...opinionForm, domain: e.target.value })} />
            </div>
            <div className="form-group">
              <label htmlFor="op-stance">立场</label>
              <input id="op-stance" value={opinionForm.stance} onChange={(e) => setOpinionForm({ ...opinionForm, stance: e.target.value })} required />
            </div>
            <div className="form-group">
              <label htmlFor="op-args">论据 (逗号分隔)</label>
              <textarea id="op-args" value={opinionForm.arguments} onChange={(e) => setOpinionForm({ ...opinionForm, arguments: e.target.value })} rows={2} />
            </div>
            <button className="btn btn-primary" type="submit">添加</button>
          </form>
          <table className="table">
            <thead><tr><th>话题</th><th>领域</th><th>立场</th><th>敏感度</th></tr></thead>
            <tbody>
              {opinions.map((op) => (
                <tr key={op.id}>
                  <td>{op.topic}</td>
                  <td>{op.domain}</td>
                  <td>{op.stance}</td>
                  <td>{op.sensitivity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}

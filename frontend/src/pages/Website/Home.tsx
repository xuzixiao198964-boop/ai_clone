import { Link } from 'react-router-dom';

const features = [
  { title: '智能对话', desc: '基于大语言模型的个性化对话体验，自然流畅' },
  { title: '记忆系统', desc: '长期记忆、情景记忆，让AI真正记住你' },
  { title: '人格画像', desc: '5维度22指标精准建模，打造独特数字分身' },
  { title: '情感感知', desc: '实时情绪识别与共情回应，温暖陪伴' },
  { title: '知识图谱', desc: '关系网络、生活时间线、兴趣图谱全覆盖' },
  { title: '成长档案', desc: '性格成长日志与时间胶囊，记录蜕变轨迹' },
];

const steps = [
  { num: '1', title: '创建账号', desc: '注册并创建你的AI数字分身' },
  { num: '2', title: '导入数据建立人格', desc: '上传对话记录、日记等个人数据，建立专属人格' },
  { num: '3', title: '开始对话', desc: '与你的数字分身畅聊，体验AI的成长' },
];

export default function Home() {
  return (
    <div className="website-home">
      <section className="hero-section">
        <h1 className="hero-title">最懂你的AI数字分身</h1>
        <p className="hero-subtitle">
          基于先进大语言模型，融合记忆系统、人格建模与情感引擎，打造一个真正理解你的数字分身
        </p>
        <Link to="/app/register" className="btn btn-primary hero-cta">
          开始体验
        </Link>
      </section>

      <section className="features-section">
        <h2 className="section-title">核心能力</h2>
        <div className="features-grid">
          {features.map((f) => (
            <div key={f.title} className="feature-card">
              <h3>{f.title}</h3>
              <p>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="steps-section">
        <h2 className="section-title">三步开始</h2>
        <div className="steps-grid">
          {steps.map((s) => (
            <div key={s.num} className="step-card">
              <span className="step-num">{s.num}</span>
              <h3>{s.title}</h3>
              <p>{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="cta-banner">
        <h2>准备好了吗？</h2>
        <p>立即创建你的AI数字分身，开启全新体验</p>
        <Link to="/app/register" className="btn btn-primary hero-cta">
          免费注册
        </Link>
      </section>
    </div>
  );
}

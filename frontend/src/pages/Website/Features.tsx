const featureBlocks = [
  {
    title: 'LLM对话',
    subtitle: '基于大语言模型的个性化对话',
    desc: '利用先进的大语言模型技术，结合用户个人数据与人格特征，实现自然、流畅且富有个性的对话体验。每次交流都经过精心调优，确保回复既准确又具有人情味。',
  },
  {
    title: '记忆系统',
    subtitle: '长期记忆、事件记忆、偏好追踪',
    desc: '多层级记忆架构确保AI数字分身能够记住重要事件、个人偏好和长期经历。语义记忆保存知识，情景记忆记录事件，偏好追踪让AI真正了解你的喜好。',
  },
  {
    title: '人格画像',
    subtitle: '5维度22指标的精准建模',
    desc: '基于Big Five人格模型扩展而来的多维度评估体系，从开放性、尽责性、外向性、宜人性、神经质等维度全面刻画人格特征，打造真正独一无二的数字分身。',
  },
  {
    title: '情感引擎',
    subtitle: '实时情绪感知与共情回应',
    desc: '先进的情感计算引擎能够实时分析对话中的情绪信号，识别快乐、悲伤、愤怒等多种情绪状态，并生成具有共情能力的回应，让每次对话都充满温度。',
  },
  {
    title: '知识图谱',
    subtitle: '关系网络、生活时间线、兴趣图谱',
    desc: '构建个人知识图谱，将人际关系、生活事件和兴趣爱好有机连接。通过可视化的关系网络、时间线和兴趣图谱，全面呈现用户的生活全貌。',
  },
  {
    title: '成长机制',
    subtitle: '性格成长日志、时间胶囊',
    desc: '数字分身随时间不断成长和进化。性格成长日志追踪人格变化轨迹，时间胶囊功能允许封存记忆并在未来解锁，让数字分身成为你人生旅程的忠实记录者。',
  },
];

export default function Features() {
  return (
    <div className="website-features">
      <section className="features-header">
        <h1>核心功能</h1>
        <p>全方位的AI数字分身能力，为你打造最真实的虚拟自我</p>
      </section>

      <div className="feature-blocks">
        {featureBlocks.map((block, index) => (
          <div
            key={block.title}
            className={`feature-block ${index % 2 === 1 ? 'feature-block-reverse' : ''}`}
          >
            <div className="feature-block-content">
              <h2>{block.title}</h2>
              <h3>{block.subtitle}</h3>
              <p>{block.desc}</p>
            </div>
            <div className="feature-block-visual">
              <div className="feature-block-icon">{block.title.charAt(0)}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

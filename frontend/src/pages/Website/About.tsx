export default function About() {
  return (
    <div className="website-about">
      <section className="about-header">
        <h1>关于我们</h1>
        <p>致力于打造最懂你的AI数字分身</p>
      </section>

      <section className="about-section">
        <h2>我们的使命</h2>
        <p>
          AI Clone致力于利用前沿人工智能技术，为每个人创建一个真正理解自己的数字分身。
          我们相信，通过深度学习用户的记忆、性格和情感模式，AI可以成为人类最贴心的数字伙伴，
          帮助人们更好地认识自己、记录生活、传承记忆。
        </p>
      </section>

      <section className="about-section">
        <h2>技术架构</h2>
        <div className="tech-grid">
          <div className="tech-card">
            <h3>大语言模型</h3>
            <p>基于最新LLM技术，实现自然流畅的对话能力</p>
          </div>
          <div className="tech-card">
            <h3>记忆引擎</h3>
            <p>多层级记忆存储与检索系统，支持语义搜索</p>
          </div>
          <div className="tech-card">
            <h3>人格建模</h3>
            <p>多维度人格评估与动态演化算法</p>
          </div>
          <div className="tech-card">
            <h3>情感计算</h3>
            <p>实时情绪识别与共情回应生成</p>
          </div>
        </div>
      </section>

      <section className="about-section">
        <h2>隐私与安全</h2>
        <p>
          我们深知个人数据的敏感性。所有用户数据采用端到端加密存储，严格遵守数据保护法规。
          用户拥有对自己数据的完全控制权，可随时导出或删除。我们承诺绝不将用户数据用于
          未经授权的目的。
        </p>
      </section>

      <section className="about-section">
        <h2>联系我们</h2>
        <p>如有任何问题或合作意向，请通过以下方式联系我们：</p>
        <ul className="contact-list">
          <li>邮箱：contact@aiclone.com</li>
          <li>GitHub：github.com/aiclone</li>
        </ul>
      </section>
    </div>
  );
}

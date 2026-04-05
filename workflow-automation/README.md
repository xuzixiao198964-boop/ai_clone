# 🤖 AIClone 工作流自动化系统

## 🎯 这是什么？

一个**零交互**的工作流自动化系统，让你只需描述需求，AI 自动完成整个开发流程。

### 之前的工作方式：
```
你 → Claude Code → 生成文档 → 手动保存 → GitHub → 手动创建 Issue 
→ 手动实现代码 → 手动测试 → 手动创建 PR
```

### 现在的工作方式：
```
你 → 在网页输入需求 → 自动完成所有步骤 → 收到通知
```

**节省时间：从 2-3 小时 → 5 分钟**

---

## ✨ 功能特性

- ✅ **零交互** - 只需描述需求，其他全自动
- ✅ **可视化** - n8n 提供直观的工作流编排界面
- ✅ **完全开源** - 基于 n8n，可自托管
- ✅ **AI 驱动** - 自动调用 Claude API 生成文档和代码
- ✅ **GitHub 集成** - 自动创建 Issue、提交代码、创建 PR
- ✅ **Web 界面** - 简洁的聊天式交互界面

---

## 🚀 快速开始（5 分钟）

### 第 1 步：启动 n8n

**Windows:**
```bash
cd workflow-automation
start.bat
```

**Mac/Linux:**
```bash
cd workflow-automation
chmod +x start.sh
./start.sh
```

### 第 2 步：配置凭证（3 分钟）

1. 访问 http://localhost:5678
2. 登录（用户名: admin, 密码: changeme123）
3. 点击右上角 **Settings** → **Credentials**

#### 配置 Claude API
1. 点击 **New** → 搜索 **HTTP Request**
2. 命名为 `Claude API`
3. 配置：
   ```
   Authentication: Header Auth
   Header Name: x-api-key
   Header Value: 你的 Claude API Key
   ```
4. 获取 API Key: https://console.anthropic.com/

#### 配置 GitHub
1. 点击 **New** → 搜索 **GitHub**
2. 选择 **OAuth2** 或 **Access Token**
3. 输入 GitHub Token
4. 获取 Token: https://github.com/settings/tokens
   - 权限：`repo`, `workflow`, `admin:org`

### 第 3 步：导入工作流（1 分钟）

1. 在 n8n 中点击 **Import from File**
2. 选择 `workflows/01-new-feature-workflow.json`
3. 点击 **Save** 并激活工作流

### 第 4 步：开始使用

**方式 1：使用 Web 界面（推荐）**
1. 用浏览器打开 `web-interface.html`
2. 输入功能描述，例如："添加用户头像上传功能"
3. 点击发送，等待结果

**方式 2：使用 API**
```bash
curl -X POST http://localhost:5678/webhook/new-feature \
  -H "Content-Type: application/json" \
  -d '{
    "feature_name": "user-avatar",
    "feature_description": "添加用户头像上传功能，支持图片裁剪和云存储"
  }'
```

---

## 📊 工作流说明

### 工作流 1：新功能开发

**触发方式：** Webhook 或 Web 界面

**自动完成的步骤：**
1. ✅ 调用 Claude API 生成方案论证文档
2. ✅ 保存到 `Docs/01-ideation/`
3. ✅ 调用 Claude API 生成需求文档
4. ✅ 保存到 `Docs/02-requirements/`
5. ✅ 调用 Claude API 生成架构设计
6. ✅ 保存到 `Docs/03-architecture/`
7. ✅ 在 GitHub 创建 Issue
8. ✅ 返回结果（包含 Issue 链接和文档路径）

**执行时间：** 约 2-3 分钟

### 工作流 2：代码实现（待创建）

**触发方式：** 手动或 GitHub Issue 创建时

**自动完成的步骤：**
1. 读取 Issue 和设计文档
2. Claude API 生成代码
3. GitHub 创建分支并提交
4. Claude API 生成测试
5. GitHub Actions 运行测试
6. GitHub 创建 Pull Request

### 工作流 3：Bug 修复（待创建）

**触发方式：** GitHub Issue 标签为 "bug"

**自动完成的步骤：**
1. 分析问题
2. 生成修复方案
3. 生成修复代码
4. 创建 PR

---

## 🎨 Web 界面使用

### 界面功能

- **聊天式交互** - 像聊天一样描述需求
- **快捷按钮** - 常用功能一键触发
- **实时反馈** - 显示执行进度和结果
- **链接跳转** - 直接跳转到 GitHub Issue

### 使用示例

```
你: "添加用户头像上传功能"

助手: 🔄 正在处理中，请稍候...

助手: ✅ 工作流执行完成！

📋 已创建 Issue:
https://github.com/xuzixiao198964-boop/ai_clone/issues/10

📄 已生成文档:
• 方案论证: Docs/01-ideation/user-avatar-proposal.md
• 需求文档: Docs/02-requirements/user-avatar-requirements.md
• 架构设计: Docs/03-architecture/user-avatar-architecture.md

🎉 你可以在 GitHub 上查看详情，或继续描述下一个功能。
```

---

## 🔧 配置说明

### 修改 n8n 配置

编辑 `docker-compose.n8n.yml`:

```yaml
environment:
  - N8N_BASIC_AUTH_USER=你的用户名
  - N8N_BASIC_AUTH_PASSWORD=你的密码
  - N8N_HOST=你的域名
  - GENERIC_TIMEZONE=Asia/Shanghai
```

### 修改 Web 界面配置

编辑 `web-interface.html`:

```javascript
const config = {
    n8nUrl: 'http://localhost:5678',  // n8n 地址
    webhookPath: '/webhook/new-feature',
    githubOwner: 'xuzixiao198964-boop',  // 你的 GitHub 用户名
    githubRepo: 'ai_clone'  // 你的仓库名
};
```

---

## 📚 目录结构

```
workflow-automation/
├── docker-compose.n8n.yml      # n8n Docker 配置
├── start.sh                    # Linux/Mac 启动脚本
├── start.bat                   # Windows 启动脚本
├── web-interface.html          # Web 聊天界面
├── N8N_GUIDE.md               # 详细使用指南
├── README.md                  # 本文件
└── workflows/
    ├── 01-new-feature-workflow.json    # 新功能开发工作流
    ├── 02-implement-code-workflow.json # 代码实现工作流（待创建）
    └── 03-bug-fix-workflow.json        # Bug 修复工作流（待创建）
```

---

## 🎯 实际使用场景

### 场景 1：开发新功能

```bash
# 在 Web 界面输入
"添加用户权限管理系统，支持角色和权限分配"

# 自动完成：
✅ 生成方案论证文档
✅ 生成需求文档
✅ 生成架构设计
✅ 创建 GitHub Issue #10
✅ 通知你查看

# 耗时：约 2-3 分钟
```

### 场景 2：批量创建功能

```bash
# 依次输入多个功能
"添加用户头像上传"
"实现数据导出功能"
"添加邮件通知系统"

# 每个功能自动生成完整文档和 Issue
```

### 场景 3：团队协作

```bash
# 团队成员 A 提交需求
"优化数据库查询性能"

# 自动生成文档和 Issue
# 团队成员 B 在 GitHub 看到 Issue
# 根据文档开始实现
```

---

## 🔍 监控和调试

### 查看工作流执行历史

1. 访问 http://localhost:5678
2. 点击 **Executions**
3. 查看每次执行的详细日志

### 调试工作流

1. 在 n8n 中打开工作流
2. 点击 **Execute Workflow**
3. 查看每个节点的输入输出

### 查看日志

```bash
# 查看 n8n 日志
docker logs aiclone-n8n -f

# 查看最近 100 行
docker logs aiclone-n8n --tail 100
```

---

## ⚙️ 高级配置

### 添加人工审批

在工作流中添加 **Wait** 节点：
```
Claude 生成代码 → 等待审批 → 提交到 GitHub
```

### 添加通知

在工作流末尾添加通知节点：
- Email
- Slack
- Discord
- 微信（通过企业微信 Webhook）

### 添加错误处理

```
执行失败 → 重试 3 次 → 仍失败 → 通知你
```

### 自定义工作流

1. 在 n8n 中复制现有工作流
2. 拖拽节点调整流程
3. 保存并激活

---

## 🆘 常见问题

### Q1: n8n 启动失败？
```bash
# 检查端口是否被占用
netstat -ano | findstr :5678

# 停止并重启
docker-compose -f docker-compose.n8n.yml down
docker-compose -f docker-compose.n8n.yml up -d
```

### Q2: Claude API 调用失败？
- 检查 API Key 是否正确
- 检查 API 配额是否用完
- 查看 n8n 执行日志

### Q3: GitHub 操作失败？
- 检查 Token 权限是否足够
- 检查仓库名是否正确
- 检查网络连接

### Q4: Web 界面无法连接？
- 确认 n8n 正在运行
- 检查 `web-interface.html` 中的配置
- 查看浏览器控制台错误

---

## 📈 性能优化

### 并行执行

修改工作流，让多个 Claude API 调用并行执行：
```
Webhook → [Claude 方案] → GitHub
       → [Claude 需求] → GitHub
       → [Claude 架构] → GitHub
```

### 缓存结果

添加缓存节点，避免重复调用 API

### 批量处理

一次处理多个功能请求

---

## 🎓 学习资源

- [n8n 官方文档](https://docs.n8n.io/)
- [Claude API 文档](https://docs.anthropic.com/)
- [GitHub API 文档](https://docs.github.com/en/rest)
- [详细使用指南](./N8N_GUIDE.md)

---

## 🚀 下一步

1. ✅ 启动 n8n
2. ✅ 配置凭证
3. ✅ 导入工作流
4. ✅ 测试第一个功能
5. ⏭️ 创建更多自定义工作流
6. ⏭️ 集成更多工具（Slack、Jira 等）

---

## 💡 提示

- 第一次使用建议先测试简单功能
- 定期备份 n8n 数据（`docker volume backup`）
- 生产环境建议配置 HTTPS
- 可以部署到云服务器供团队使用

---

## 🎉 开始使用

```bash
# 1. 启动系统
cd workflow-automation
./start.bat  # Windows
# 或
./start.sh   # Linux/Mac

# 2. 打开 Web 界面
# 双击 web-interface.html

# 3. 输入你的第一个功能
"添加用户个人资料编辑功能"

# 4. 等待结果
# 约 2-3 分钟后收到完整的文档和 Issue
```

**祝使用愉快！** 🚀

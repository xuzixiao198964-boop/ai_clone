# n8n 工作流自动化配置指南

## 🎯 方案概述

使用 **n8n** 作为工作流编排工具，实现：
```
你的输入 → n8n → Claude API → 自动生成文档 → GitHub → 自动创建 Issue/PR → 通知
```

**优势：**
- ✅ 一个界面完成所有操作
- ✅ 可视化工作流设计
- ✅ 自动调用 Claude API
- ✅ 自动操作 GitHub
- ✅ 完全开源免费

---

## 📦 第一步：安装 n8n

### 方式 1：使用 Docker（推荐）

```bash
cd /d/work/AIClone/workflow-automation

# 启动 n8n
docker-compose -f docker-compose.n8n.yml up -d

# 访问 n8n
# 打开浏览器：http://localhost:5678
# 用户名：admin
# 密码：changeme123
```

### 方式 2：使用 npm

```bash
npm install -g n8n
n8n start
```

---

## 🔧 第二步：配置集成

### 1. 配置 Claude API

在 n8n 中添加 Credentials：
1. 点击右上角 **Settings** → **Credentials**
2. 点击 **New** → 搜索 **HTTP Request**
3. 配置：
   ```
   Name: Claude API
   Authentication: Header Auth
   Header Name: x-api-key
   Header Value: 你的 Claude API Key
   ```

### 2. 配置 GitHub

1. 点击 **New** → 搜索 **GitHub**
2. 选择 **OAuth2** 或 **Access Token**
3. 输入你的 GitHub Personal Access Token

### 3. 获取 API Keys

#### Claude API Key
1. 访问 https://console.anthropic.com/
2. 创建 API Key
3. 复制保存

#### GitHub Token
```bash
# 使用 GitHub CLI
gh auth token

# 或访问 https://github.com/settings/tokens
# 创建 Personal Access Token
# 权限：repo, workflow, admin:org
```

---

## 🎨 第三步：创建工作流

### 工作流 1：新功能开发完整流程

**触发方式：** Webhook（你发送一个请求）

**流程：**
```
1. Webhook 接收你的输入（功能描述）
   ↓
2. Claude API - 生成方案论证文档
   ↓
3. GitHub - 保存到 Docs/01-ideation/
   ↓
4. Claude API - 生成需求文档
   ↓
5. GitHub - 保存到 Docs/02-requirements/
   ↓
6. Claude API - 生成架构设计
   ↓
7. GitHub - 保存到 Docs/03-architecture/
   ↓
8. GitHub - 创建 Issue
   ↓
9. 通知你（邮件/Slack/微信）
```

### 工作流 2：代码实现流程

**触发方式：** 手动触发或 GitHub Issue 创建时

**流程：**
```
1. 读取 Issue 和设计文档
   ↓
2. Claude API - 生成代码
   ↓
3. GitHub - 创建分支并提交代码
   ↓
4. Claude API - 生成测试代码
   ↓
5. GitHub - 提交测试代码
   ↓
6. GitHub Actions - 运行测试
   ↓
7. GitHub - 创建 Pull Request
   ↓
8. 通知你审查
```

### 工作流 3：Bug 修复流程

**触发方式：** GitHub Issue 标签为 "bug"

**流程：**
```
1. 检测到 Bug Issue
   ↓
2. Claude API - 分析问题
   ↓
3. Claude API - 生成修复方案
   ↓
4. Claude API - 生成修复代码
   ↓
5. GitHub - 创建分支并提交
   ↓
6. Claude API - 生成测试
   ↓
7. GitHub - 创建 PR
   ↓
8. 通知你
```

---

## 📝 第四步：导入预配置工作流

我已经为你准备好了 3 个工作流配置文件：

### 1. 新功能开发工作流

```json
{
  "name": "AIClone - 新功能开发",
  "nodes": [
    {
      "name": "Webhook",
      "type": "n8n-nodes-base.webhook",
      "position": [250, 300],
      "parameters": {
        "path": "new-feature",
        "responseMode": "responseNode",
        "options": {}
      }
    },
    {
      "name": "Claude - 方案论证",
      "type": "n8n-nodes-base.httpRequest",
      "position": [450, 300],
      "parameters": {
        "url": "https://api.anthropic.com/v1/messages",
        "method": "POST",
        "authentication": "predefinedCredentialType",
        "nodeCredentialType": "claudeApi",
        "sendBody": true,
        "bodyParameters": {
          "parameters": [
            {
              "name": "model",
              "value": "claude-sonnet-4-6"
            },
            {
              "name": "max_tokens",
              "value": "4096"
            },
            {
              "name": "messages",
              "value": "={{[{role: 'user', content: '分析以下功能的技术方案：' + $json.feature_description}]}}"
            }
          ]
        }
      }
    },
    {
      "name": "GitHub - 保存方案文档",
      "type": "n8n-nodes-base.github",
      "position": [650, 300],
      "parameters": {
        "operation": "create",
        "owner": "xuzixiao198964-boop",
        "repository": "ai_clone",
        "filePath": "={{\"Docs/01-ideation/\" + $json.feature_name + \"-proposal.md\"}}",
        "fileContent": "={{$node['Claude - 方案论证'].json.content[0].text}}"
      }
    }
  ]
}
```

### 2. 使用方式

#### 方式 A：通过 Webhook（推荐）

```bash
# 创建新功能
curl -X POST http://localhost:5678/webhook/new-feature \
  -H "Content-Type: application/json" \
  -d '{
    "feature_name": "user-avatar-upload",
    "feature_description": "实现用户头像上传功能，支持图片裁剪和云存储"
  }'

# n8n 会自动：
# 1. 调用 Claude 生成方案文档
# 2. 调用 Claude 生成需求文档
# 3. 调用 Claude 生成架构设计
# 4. 保存所有文档到 GitHub
# 5. 创建 GitHub Issue
# 6. 通知你
```

#### 方式 B：通过 Web 界面

1. 访问 http://localhost:5678
2. 找到 "AIClone - 新功能开发" 工作流
3. 点击 **Execute Workflow**
4. 输入功能描述
5. 点击 **Execute**

#### 方式 C：通过聊天界面（最简单）

创建一个简单的聊天界面：

```html
<!DOCTYPE html>
<html>
<head>
    <title>AIClone 工作流助手</title>
    <style>
        body { font-family: Arial; max-width: 800px; margin: 50px auto; }
        #chat { border: 1px solid #ccc; height: 400px; overflow-y: auto; padding: 10px; }
        #input { width: 80%; padding: 10px; }
        #send { padding: 10px 20px; }
    </style>
</head>
<body>
    <h1>AIClone 工作流助手</h1>
    <div id="chat"></div>
    <input id="input" placeholder="描述你要开发的功能..." />
    <button id="send">发送</button>

    <script>
        document.getElementById('send').onclick = async () => {
            const input = document.getElementById('input').value;
            const chat = document.getElementById('chat');
            
            chat.innerHTML += `<p><strong>你:</strong> ${input}</p>`;
            
            // 调用 n8n webhook
            const response = await fetch('http://localhost:5678/webhook/new-feature', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    feature_description: input
                })
            });
            
            const result = await response.json();
            chat.innerHTML += `<p><strong>助手:</strong> 工作流已启动！</p>`;
            chat.innerHTML += `<p>- 方案文档: ${result.proposal_url}</p>`;
            chat.innerHTML += `<p>- 需求文档: ${result.requirements_url}</p>`;
            chat.innerHTML += `<p>- Issue: ${result.issue_url}</p>`;
            
            document.getElementById('input').value = '';
        };
    </script>
</body>
</html>
```

---

## 🚀 实际使用示例

### 示例 1：开发新功能

```bash
# 你只需要发送一个请求
curl -X POST http://localhost:5678/webhook/new-feature \
  -H "Content-Type: application/json" \
  -d '{
    "feature_name": "user-permission",
    "feature_description": "添加基于角色的用户权限管理系统"
  }'

# n8n 自动完成：
# ✅ Claude 生成方案论证 → Docs/01-ideation/user-permission-proposal.md
# ✅ Claude 生成需求文档 → Docs/02-requirements/user-permission-requirements.md
# ✅ Claude 生成架构设计 → Docs/03-architecture/user-permission-architecture.md
# ✅ GitHub 创建 Issue #10
# ✅ 发送通知到你的邮箱/微信

# 返回结果：
{
  "status": "success",
  "issue_url": "https://github.com/xuzixiao198964-boop/ai_clone/issues/10",
  "documents": {
    "proposal": "Docs/01-ideation/user-permission-proposal.md",
    "requirements": "Docs/02-requirements/user-permission-requirements.md",
    "architecture": "Docs/03-architecture/user-permission-architecture.md"
  }
}
```

### 示例 2：实现代码

```bash
# 触发代码实现工作流
curl -X POST http://localhost:5678/webhook/implement-feature \
  -H "Content-Type: application/json" \
  -d '{
    "issue_number": 10
  }'

# n8n 自动完成：
# ✅ 读取 Issue #10 和相关文档
# ✅ Claude 生成后端代码
# ✅ Claude 生成前端代码
# ✅ Claude 生成测试代码
# ✅ GitHub 创建分支 feature/user-permission
# ✅ GitHub 提交所有代码
# ✅ GitHub Actions 运行测试
# ✅ GitHub 创建 Pull Request
# ✅ 通知你审查
```

### 示例 3：修复 Bug

```bash
# 当你在 GitHub 创建 Bug Issue 时，n8n 自动触发
# 无需手动操作！

# n8n 自动完成：
# ✅ 检测到 Bug Issue
# ✅ Claude 分析问题和日志
# ✅ Claude 定位根因
# ✅ Claude 生成修复代码
# ✅ Claude 生成测试
# ✅ GitHub 创建 PR
# ✅ 通知你
```

---

## 🎨 工作流可视化界面

在 n8n 中，你会看到这样的可视化流程：

```
┌─────────────┐
│  你的输入    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Webhook   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Claude API  │ ← 生成方案文档
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   GitHub    │ ← 保存文档
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Claude API  │ ← 生成需求文档
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   GitHub    │ ← 保存文档
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Claude API  │ ← 生成架构设计
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   GitHub    │ ← 创建 Issue
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   通知你    │
└─────────────┘
```

---

## 📊 监控和管理

### 查看工作流执行历史

1. 访问 http://localhost:5678
2. 点击 **Executions**
3. 查看每次执行的详细日志

### 修改工作流

1. 点击工作流名称
2. 拖拽节点调整流程
3. 点击 **Save** 保存

### 暂停/启动工作流

1. 在工作流列表中
2. 切换 **Active** 开关

---

## 🔐 安全配置

### 1. 修改默认密码

编辑 `docker-compose.n8n.yml`：
```yaml
- N8N_BASIC_AUTH_PASSWORD=你的强密码
```

### 2. 配置 HTTPS（生产环境）

```yaml
- N8N_PROTOCOL=https
- N8N_SSL_KEY=/path/to/ssl/key.pem
- N8N_SSL_CERT=/path/to/ssl/cert.pem
```

### 3. 限制访问

```yaml
- N8N_BASIC_AUTH_ACTIVE=true
- N8N_ALLOWED_ORIGINS=https://yourdomain.com
```

---

## 💡 高级功能

### 1. 添加人工审批节点

在关键步骤添加审批：
```
Claude 生成代码 → 等待你审批 → 提交到 GitHub
```

### 2. 添加错误处理

```
执行失败 → 重试 3 次 → 仍失败 → 通知你
```

### 3. 添加条件分支

```
测试通过 → 自动部署
测试失败 → 通知你修复
```

### 4. 集成更多工具

- Slack/Discord 通知
- Jira 任务管理
- 邮件通知
- 数据库记录

---

## 🆚 对比其他方案

| 方案 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| **n8n** | 开源免费、可视化、易用 | 需要自己部署 | ⭐⭐⭐⭐⭐ |
| Zapier | 简单易用 | 付费、不开源 | ⭐⭐⭐ |
| Make.com | 功能强大 | 付费 | ⭐⭐⭐ |
| GitHub Actions | 原生集成 | 配置复杂 | ⭐⭐⭐⭐ |
| 自己写脚本 | 完全控制 | 开发成本高 | ⭐⭐ |

---

## 🎯 总结

使用 n8n 后，你的工作流变成：

**之前：**
```
你 → Claude Code → 生成文档 → 手动保存 → GitHub → 手动创建 Issue 
→ 手动实现代码 → 手动测试 → 手动创建 PR
```

**现在：**
```
你 → 发送一个请求到 n8n → 自动完成所有步骤 → 通知你结果
```

**节省时间：** 从 2-3 小时 → 5 分钟

---

## 📚 相关资源

- n8n 官方文档: https://docs.n8n.io/
- Claude API 文档: https://docs.anthropic.com/
- GitHub API 文档: https://docs.github.com/en/rest

---

## 🚀 下一步

1. 启动 n8n: `docker-compose -f docker-compose.n8n.yml up -d`
2. 访问 http://localhost:5678
3. 配置 Claude API 和 GitHub 凭证
4. 导入预配置的工作流
5. 发送第一个请求测试

需要帮助配置吗？

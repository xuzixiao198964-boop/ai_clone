# AIClone 项目工作流快速开始指南

## 🎯 工作流概览

本项目使用 **GitHub Projects + Claude Code + VSCode** 的完整开发工作流。

## 📦 第一步：安装必要工具

### 1. VSCode 扩展
在 VSCode 中安装以下扩展：
- **GitHub Pull Requests and Issues** (官方)
- **GitHub Actions**
- **GitLens** (可选，增强 Git 功能)

### 2. 配置 GitHub CLI（可选但推荐）
```bash
# Windows 使用 winget 安装
winget install --id GitHub.cli

# 登录
gh auth login

# 验证
gh auth status
```

## 🚀 第二步：创建 GitHub Project

### 方式 1：通过 GitHub 网页
1. 访问 https://github.com/xuzixiao198964-boop/ai_clone
2. 点击 **Projects** 标签
3. 点击 **New project**
4. 选择 **Board** 视图
5. 命名为 "AIClone 开发工作流"

### 方式 2：通过 GitHub CLI
```bash
cd /d/work/AIClone
gh project create --owner xuzixiao198964-boop --title "AIClone 开发工作流"
```

### 配置 Project 列
创建以下列（从左到右）：
1. 📋 **Backlog** - 待办事项
2. 🎯 **方案论证** - 技术方案分析
3. 📝 **需求分析** - 需求编写与评审
4. 🏗️ **架构设计** - 架构设计与评审
5. 🎨 **详细设计** - 详细设计与评审
6. 💻 **开发中** - 正在开发
7. 🧪 **测试中** - 单元测试和集成测试
8. 🔍 **代码评审** - 等待评审
9. 🚀 **待部署** - 准备部署
10. ✅ **已完成** - 已上线

## 💡 第三步：使用 Claude Code 开发

### 场景 1：开发新功能

#### 1. 创建 GitHub Issue
```bash
# 方式 1：通过 GitHub CLI
gh issue create --title "添加用户权限管理功能" --body "$(cat <<EOF
## 功能描述
实现基于角色的用户权限管理系统

## 工作流阶段
- [ ] 方案论证
- [ ] 需求编写
- [ ] 需求评审
- [ ] 架构设计
- [ ] 架构评审
- [ ] 详细设计
- [ ] 开发实现
- [ ] 单元测试
- [ ] 集成测试
- [ ] 部署

## 验收标准
- [ ] 支持角色创建和管理
- [ ] 支持权限分配
- [ ] 测试覆盖率 > 80%
EOF
)" --label "feature"

# 方式 2：在 VSCode 中
# Ctrl+Shift+P → "GitHub Issues: Create Issue"
```

#### 2. 在 Claude Code 中开始工作

**阶段 1：方案论证**
```
你: "我要开发用户权限管理功能（Issue #5），先帮我分析技术方案"

Claude Code 会：
1. 分析 RBAC vs ABAC 方案
2. 对比优缺点
3. 推荐最适合的方案
4. 生成方案文档到 Docs/01-ideation/permission-system-proposal.md
```

**阶段 2：需求编写**
```
你: "基于方案生成详细需求文档"

Claude Code 会：
1. 阅读方案文档
2. 编写功能需求和非功能需求
3. 创建用户故事
4. 生成需求文档到 Docs/02-requirements/permission-system-requirements.md
```

**阶段 3：架构设计**
```
你: "设计权限系统的架构"

Claude Code 会：
1. 设计系统架构图（Mermaid）
2. 设计数据库模型
3. 定义 API 接口
4. 生成架构文档到 Docs/03-architecture/permission-system-architecture.md
```

**阶段 4：详细设计**
```
你: "为权限检查中间件编写详细设计"

Claude Code 会：
1. 设计类图和序列图
2. 编写接口定义
3. 设计数据结构
4. 生成详细设计到 Docs/04-detailed-design/permission-middleware-design.md
```

**阶段 5：开发实现**
```
你: "根据设计实现权限系统"

Claude Code 会：
1. 创建功能分支
2. 实现后端代码
3. 实现前端代码
4. 添加必要注释
```

**阶段 6：编写测试**
```
你: "为权限系统编写单元测试和集成测试"

Claude Code 会：
1. 编写后端测试
2. 编写前端测试
3. 确保覆盖率 > 80%
4. 运行测试并修复问题
```

**阶段 7：提交代码**
```
你: "/commit"

Claude Code 会：
1. 生成规范的 commit message
2. 自动关联 Issue
3. 格式: "feat: 实现用户权限管理功能 (#5)"
```

#### 3. 更新 GitHub Project

```bash
# 手动更新（在 GitHub 网页）
# 或使用 CLI
gh issue edit 5 --add-label "in-progress"

# 移动到对应列
# 在 GitHub Project 中拖动卡片到对应列
```

#### 4. 创建 Pull Request

```bash
# 推送分支
git push origin feature/permission-system

# 创建 PR
gh pr create --title "feat: 实现用户权限管理功能" --body "$(cat <<EOF
## 功能说明
实现了基于 RBAC 的用户权限管理系统

## 关联 Issue
Closes #5

## 变更内容
- 添加角色管理 API
- 添加权限检查中间件
- 添加前端权限管理页面
- 添加单元测试和集成测试

## 测试情况
- 单元测试覆盖率: 85%
- 集成测试: 全部通过
- 手动测试: 已完成

## 检查清单
- [x] 代码符合规范
- [x] 测试通过
- [x] 文档已更新
- [x] 无安全漏洞

## 截图
<!-- 如有需要，添加截图 -->
EOF
)"
```

### 场景 2：修复 Bug

```
# 1. 创建 Bug Issue
gh issue create --title "修复登录页面样式问题" --label "bug"

# 2. 在 Claude Code 中
你: "修复 Issue #6 中的登录页面样式问题"

Claude Code 会：
1. 分析问题
2. 定位根因
3. 修复代码
4. 编写测试
5. 验证修复

# 3. 提交
你: "/commit"
# 输出: "fix: 修复登录页面样式问题 (#6)"

# 4. 创建 PR
gh pr create --title "fix: 修复登录页面样式问题" --body "Fixes #6"
```

### 场景 3：代码评审

```
# 在 VSCode 中查看 PR
# Ctrl+Shift+P → "GitHub Pull Requests: Review Pull Request"

# 或使用 Claude Code 辅助评审
你: "帮我评审这个 PR，检查代码质量、安全性和性能"

Claude Code 会：
1. 分析代码变更
2. 检查安全漏洞
3. 检查性能问题
4. 生成评审意见
```

## 🔄 第四步：日常工作流

### 每日工作流程

```bash
# 1. 查看今天的任务
gh issue list --assignee @me --state open

# 2. 在 VSCode 中打开项目
code /d/work/AIClone

# 3. 在 Claude Code 中开始工作
# 直接对话描述你要做的事情

# 4. 定期提交
# 使用 /commit 生成规范的提交信息

# 5. 更新 GitHub Project
# 在网页或 VSCode 中拖动卡片更新状态
```

### 使用 Claude Code 的技巧

#### 1. 让 Claude 记住项目偏好
```
你: "记住：本项目使用 Python FastAPI + React TypeScript，
每次实现新功能前必须先生成设计文档，
代码提交前必须运行测试"
```

#### 2. 使用 Plan Mode 处理复杂任务
```
你: "我要实现一个复杂的数据同步功能，先制定计划"

Claude 会进入 Plan Mode：
1. 分析需求
2. 制定详细计划
3. 等待你审批
4. 审批后执行
```

#### 3. 使用 Skills
```
/commit          # 生成规范的提交信息
/simplify        # 优化和简化代码
```

#### 4. 引用 Issue 和文档
```
你: "根据 Issue #5 和 Docs/03-architecture/permission-system-architecture.md 实现权限系统"

Claude 会：
1. 读取 Issue 内容
2. 读取架构文档
3. 按照要求实现
```

## 📊 第五步：监控和追踪

### 在 GitHub Project 中查看进度
1. 访问 Project Board
2. 查看各列的卡片数量
3. 识别瓶颈环节

### 使用 GitHub Actions 自动化
项目已配置 CI/CD，每次推送会自动：
- 运行后端测试
- 运行前端测试
- 更新测试覆盖率
- 自动更新 Project 状态

### 查看测试覆盖率
```bash
# 后端
cd backend
pytest --cov=app tests/ --cov-report=html
# 打开 htmlcov/index.html

# 前端
cd frontend
npm run test:coverage
# 打开 coverage/index.html
```

## 🎓 最佳实践

### 1. 文档先行
- 先写方案文档再写代码
- 先写需求文档再设计架构
- 先写设计文档再实现功能

### 2. 小步提交
- 每完成一个小功能就提交
- 提交信息要清晰
- 关联对应的 Issue

### 3. 测试驱动
- 代码和测试同步开发
- 保持测试覆盖率 > 80%
- 测试要覆盖边界情况

### 4. 持续集成
- 每次提交都运行测试
- 修复失败的测试
- 不要跳过 CI 检查

### 5. 代码评审
- 重要变更必须经过评审
- 使用评审检查清单
- 及时响应评审意见

## 🛠️ 常用命令速查

### Git 命令
```bash
# 创建功能分支
git checkout -b feature/功能名

# 查看状态
git status

# 提交（使用 Claude Code 的 /commit）
/commit

# 推送
git push origin feature/功能名

# 合并
git checkout main
git merge feature/功能名
```

### GitHub CLI 命令
```bash
# 查看 Issues
gh issue list

# 创建 Issue
gh issue create

# 查看 PR
gh pr list

# 创建 PR
gh pr create

# 查看 PR 详情
gh pr view 123

# 合并 PR
gh pr merge 123
```

### Claude Code 命令
```bash
/commit          # 生成提交信息
/simplify        # 优化代码
/help            # 查看帮助
```

## 📚 相关文档

- [CLAUDE.md](./CLAUDE.md) - Claude Code 使用指南
- [需求评审检查清单](./Docs/checklists/requirements-review.md)
- [架构评审检查清单](./Docs/checklists/architecture-review.md)
- [代码评审检查清单](./Docs/checklists/code-review.md)

## 🆘 获取帮助

- Claude Code 帮助: `/help`
- GitHub CLI 帮助: `gh help`
- 项目问题: 在 GitHub 创建 Issue

## 🎉 开始使用

现在你已经准备好了！开始你的第一个任务：

```bash
# 1. 查看待办任务
gh issue list

# 2. 选择一个任务开始
# 3. 在 Claude Code 中描述你要做的事情
# 4. 让 Claude 帮你完成整个工作流
```

祝开发愉快！🚀

# AIClone 项目 - Claude Code 工作流指南

## 项目概述
个人 AI 数字投影（数字分身）项目，采用完整的软件开发生命周期管理。

## 技术栈
- **后端**: Python + FastAPI
- **前端**: React + TypeScript + Vite
- **数据库**: PostgreSQL
- **部署**: Docker + Docker Compose
- **测试**: Pytest + Vitest

## 开发工作流

### 完整开发流程
```
想法阶段 → 方案论证 → 需求编写 → 需求评审 → 架构设计 → 架构评审 
→ 详细设计 → 设计评审 → 开发实现 → 单元测试 → 集成测试 
→ 系统测试 → 部署方案 → 部署评审 → 生产部署 → 运维监控
```

## Claude Code 使用规范

### 1. 新功能开发流程

#### 阶段 1：想法与方案论证
```
用户: "我想添加 [功能名称]"
Claude: 
1. 分析技术可行性
2. 提出多种技术方案
3. 对比优缺点
4. 生成方案文档到 Docs/01-ideation/[功能名]-proposal.md
```

#### 阶段 2：需求编写
```
用户: "基于方案生成需求文档"
Claude:
1. 阅读方案文档
2. 编写功能需求和非功能需求
3. 创建用户故事和验收标准
4. 输出到 Docs/02-requirements/[功能名]-requirements.md
```

#### 阶段 3：架构设计
```
用户: "设计 [功能] 的架构"
Claude:
1. 设计系统架构（Mermaid 图）
2. 设计数据库模型
3. 定义 API 接口
4. 输出到 Docs/03-architecture/[功能名]-architecture.md
```

#### 阶段 4：详细设计
```
用户: "为 [模块] 编写详细设计"
Claude:
1. 设计类图和序列图
2. 编写接口定义
3. 设计数据结构
4. 输出到 Docs/04-detailed-design/[模块名]-design.md
```

#### 阶段 5：开发实现
```
用户: "根据设计实现 [功能]"
Claude:
1. 创建功能分支: git checkout -b feature/[功能名]
2. 实现后端代码（backend/app/）
3. 实现前端代码（frontend/src/）
4. 添加必要的注释
```

#### 阶段 6：单元测试
```
用户: "为 [模块] 编写单元测试"
Claude:
1. 编写后端测试（backend/tests/）
2. 编写前端测试（*.test.tsx）
3. 确保覆盖率 > 80%
4. 运行测试并修复问题
```

#### 阶段 7：集成测试
```
用户: "编写 [功能] 的集成测试"
Claude:
1. 设计端到端测试场景
2. 编写集成测试代码
3. 测试 API 集成
4. 生成测试报告
```

#### 阶段 8：提交代码
```
用户: "/commit"
Claude:
1. 生成规范的 commit message
2. 自动关联 GitHub Issue
3. 格式: "feat: 添加用户认证功能 (#123)"
```

### 2. GitHub Issue 集成

#### 创建 Issue 时的标准格式
```markdown
## 功能描述
[简要描述功能]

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

## 相关文档
- 方案文档: Docs/01-ideation/xxx.md
- 需求文档: Docs/02-requirements/xxx.md
- 架构文档: Docs/03-architecture/xxx.md

## 验收标准
- [ ] 功能正常运行
- [ ] 测试覆盖率 > 80%
- [ ] 文档已更新
- [ ] 代码已评审
```

#### 在 Claude Code 中引用 Issue
```
# 开发时
"实现 #123 中描述的用户认证功能"

# 提交时
git commit -m "feat: 实现用户登录 (#123)"

# 关闭 Issue
git commit -m "feat: 完成用户认证功能，关闭 #123"
```

### 3. 代码规范

#### Python 后端
- 遵循 PEP 8 规范
- 使用类型注解
- 函数必须有 docstring
- 测试覆盖率 > 80%

#### TypeScript 前端
- 使用 ESLint 规则
- 组件必须有 PropTypes 或 TypeScript 类型
- 每个组件必须有对应的测试文件
- 使用函数式组件和 Hooks

#### 提交信息规范
```
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式调整
refactor: 重构
test: 测试相关
chore: 构建/工具相关

示例:
feat: 添加用户认证功能 (#123)
fix: 修复登录页面样式问题 (#124)
docs: 更新 API 文档 (#125)
```

### 4. 文档要求

#### 必须维护的文档
- `Docs/个人AI数字投影（数字分身）项目需求文档V2.1补充.md` - 总需求文档
- `Docs/架构设计文档.md` - 系统架构
- `Docs/详细设计文档.md` - 详细设计
- `Docs/单元测试文档.md` - 测试文档
- `Docs/集成测试文档.md` - 集成测试

#### 新功能文档结构
```
Docs/
├── 01-ideation/
│   └── [功能名]-proposal.md
├── 02-requirements/
│   └── [功能名]-requirements.md
├── 03-architecture/
│   └── [功能名]-architecture.md
└── 04-detailed-design/
    └── [功能名]-design.md
```

### 5. 测试要求

#### 单元测试
- 每个函数/组件必须有测试
- 覆盖正常流程和异常情况
- 使用 Mock 隔离外部依赖

#### 集成测试
- 测试完整的用户流程
- 测试 API 端到端
- 测试数据库交互

#### 运行测试
```bash
# 后端测试
cd backend
pytest --cov=app tests/

# 前端测试
cd frontend
npm run test

# 完整测试
python comprehensive_test.py
```

### 6. 部署流程

#### 本地开发
```bash
# 启动后端
cd backend
docker-compose up -d

# 启动前端
cd frontend
npm run dev
```

#### 生产部署
```bash
# 使用部署脚本
python deploy_prod.py

# 或手动部署
cd backend
docker-compose -f docker-compose.yml up -d --build
```

### 7. Claude Code 记忆设置

#### 项目偏好
```
"记住：本项目使用 Python FastAPI + React TypeScript，
测试框架是 Pytest 和 Vitest，
每次实现新功能前必须先生成设计文档"
```

#### 工作流偏好
```
"记住：开发流程必须遵循完整的工作流，
从方案论证到部署的每个阶段都要有对应文档，
代码提交前必须运行测试"
```

## 评审检查清单

### 需求评审
- [ ] 需求描述清晰明确
- [ ] 验收标准可测试
- [ ] 优先级合理
- [ ] 与现有功能无冲突

### 架构评审
- [ ] 架构设计合理
- [ ] 技术选型恰当
- [ ] 可扩展性良好
- [ ] 安全性考虑充分

### 代码评审
- [ ] 代码符合规范
- [ ] 无明显性能问题
- [ ] 无安全漏洞
- [ ] 测试覆盖充分

### 测试评审
- [ ] 测试用例完整
- [ ] 覆盖率达标
- [ ] 测试通过
- [ ] 无遗漏场景

### 部署评审
- [ ] 部署文档完整
- [ ] 回滚方案明确
- [ ] 监控配置完成
- [ ] 性能测试通过

## 常用命令

### Claude Code Skills
```bash
/commit          # 生成规范的提交信息
/simplify        # 优化和简化代码
```

### Git 工作流
```bash
# 创建功能分支
git checkout -b feature/功能名

# 提交代码
git add .
git commit -m "feat: 功能描述 (#issue号)"

# 推送到远程
git push origin feature/功能名

# 合并到主分支
git checkout main
git merge feature/功能名
```

## 注意事项

1. **严格遵循工作流** - 不要跳过任何阶段
2. **文档先行** - 先写文档再写代码
3. **测试驱动** - 代码和测试同步开发
4. **小步提交** - 每完成一个小功能就提交
5. **Issue 追踪** - 所有工作都关联到 GitHub Issue
6. **代码评审** - 重要变更必须经过评审
7. **持续集成** - 每次提交都运行测试
8. **文档同步** - 代码变更时同步更新文档

## 项目结构

```
AIClone/
├── backend/              # 后端代码
│   ├── app/             # 应用代码
│   ├── tests/           # 测试代码
│   └── docker-compose.yml
├── frontend/            # 前端代码
│   ├── src/            # 源代码
│   └── tests/          # 测试代码
├── Docs/               # 项目文档
│   ├── 01-ideation/    # 方案论证
│   ├── 02-requirements/ # 需求文档
│   ├── 03-architecture/ # 架构设计
│   └── 04-detailed-design/ # 详细设计
└── CLAUDE.md           # 本文件
```

## 获取帮助

- 查看帮助: `/help`
- 反馈问题: https://github.com/anthropics/claude-code/issues

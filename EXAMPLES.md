# Claude Code 实战示例

## 示例 1：开发新功能 - 用户头像上传

### 完整对话流程

#### 阶段 1：创建 Issue 并开始方案论证

```
你: "我要添加用户头像上传功能，先帮我创建 Issue 并分析技术方案"

Claude Code:
我来帮你创建 Issue 并分析技术方案。

[创建 Issue #1: 添加用户头像上传功能]

现在让我分析技术方案：

**方案 1：本地文件存储**
优点：
- 实现简单
- 无额外成本
- 访问速度快

缺点：
- 扩展性差
- 备份困难
- 不支持 CDN

**方案 2：云存储（推荐）**
优点：
- 可扩展
- 自动备份
- 支持 CDN
- 专业的图片处理

缺点：
- 有一定成本
- 需要配置

**推荐方案：使用云存储（阿里云 OSS 或 AWS S3）**

[生成文档到 Docs/01-ideation/avatar-upload-proposal.md]
```

#### 阶段 2：需求编写

```
你: "基于推荐方案生成详细需求文档"

Claude Code:
我来编写详细需求文档。

**功能需求：**
1. 用户可以上传头像图片
2. 支持 JPG、PNG、GIF 格式
3. 图片大小限制 5MB
4. 自动裁剪为正方形
5. 生成多种尺寸（原图、大、中、小）

**非功能需求：**
1. 上传响应时间 < 3秒
2. 支持并发上传
3. 图片存储安全可靠
4. 支持 HTTPS 访问

**验收标准：**
- [ ] 用户可以选择并上传图片
- [ ] 上传成功后显示预览
- [ ] 图片自动同步到个人资料
- [ ] 测试覆盖率 > 80%

[生成文档到 Docs/02-requirements/avatar-upload-requirements.md]
```

#### 阶段 3：架构设计

```
你: "设计头像上传的架构"

Claude Code:
我来设计系统架构。

**系统架构：**

```mermaid
graph LR
    A[前端] -->|上传请求| B[后端 API]
    B -->|验证| C[文件验证服务]
    C -->|处理| D[图片处理服务]
    D -->|上传| E[云存储 OSS]
    E -->|返回 URL| B
    B -->|更新| F[数据库]
    B -->|返回结果| A
```

**API 设计：**
- POST /api/users/avatar - 上传头像
- GET /api/users/{id}/avatar - 获取头像 URL
- DELETE /api/users/avatar - 删除头像

**数据库设计：**
```sql
ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500);
ALTER TABLE users ADD COLUMN avatar_thumbnail_url VARCHAR(500);
```

[生成文档到 Docs/03-architecture/avatar-upload-architecture.md]
```

#### 阶段 4：详细设计

```
你: "为头像上传 API 编写详细设计"

Claude Code:
我来编写详细设计。

**接口定义：**

```python
@router.post("/users/avatar")
async def upload_avatar(
    file: UploadFile,
    current_user: User = Depends(get_current_user),
    oss_service: OSSService = Depends()
) -> AvatarResponse:
    """
    上传用户头像
    
    Args:
        file: 上传的图片文件
        current_user: 当前登录用户
        oss_service: OSS 服务
        
    Returns:
        AvatarResponse: 包含头像 URL
        
    Raises:
        HTTPException: 文件格式或大小不符合要求
    """
```

**处理流程：**
1. 验证文件格式和大小
2. 生成唯一文件名
3. 图片处理（裁剪、压缩）
4. 上传到 OSS
5. 更新数据库
6. 返回 URL

[生成文档到 Docs/04-detailed-design/avatar-upload-api-design.md]
```

#### 阶段 5：实现代码

```
你: "根据设计实现头像上传功能"

Claude Code:
我来实现代码。

[创建分支 feature/avatar-upload]

**后端实现：**
1. backend/app/services/oss.py - OSS 服务
2. backend/app/services/image.py - 图片处理
3. backend/app/routers/avatar.py - API 路由
4. backend/app/schemas.py - 数据模型

**前端实现：**
1. frontend/src/components/AvatarUpload.tsx - 上传组件
2. frontend/src/api/avatar.ts - API 调用
3. frontend/src/pages/Profile/Profile.tsx - 集成到个人资料页

[代码已实现]
```

#### 阶段 6：编写测试

```
你: "为头像上传功能编写单元测试和集成测试"

Claude Code:
我来编写测试。

**单元测试：**
- backend/tests/test_oss_service.py
- backend/tests/test_image_service.py
- backend/tests/test_avatar_router.py
- frontend/src/components/AvatarUpload.test.tsx

**集成测试：**
- tests/integration/test_avatar_upload_flow.py

[运行测试]
✅ 后端测试: 25 passed, 覆盖率 87%
✅ 前端测试: 12 passed, 覆盖率 82%
✅ 集成测试: 5 passed

所有测试通过！
```

#### 阶段 7：提交代码

```
你: "/commit"

Claude Code:
生成提交信息：

feat: 实现用户头像上传功能 (#1)

- 添加 OSS 云存储服务
- 实现图片处理（裁剪、压缩）
- 添加头像上传 API
- 添加前端上传组件
- 添加单元测试和集成测试
- 测试覆盖率 > 80%

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>

[已提交]
```

#### 阶段 8：创建 Pull Request

```
你: "创建 PR"

Claude Code:
我来创建 Pull Request。

[推送分支到远程]
[创建 PR #1]

标题: feat: 实现用户头像上传功能
关联: Closes #1

PR 已创建: https://github.com/xuzixiao198964-boop/ai_clone/pull/1
```

---

## 示例 2：修复 Bug - 登录超时问题

### 完整对话流程

```
你: "用户反馈登录经常超时，帮我分析并修复这个问题"

Claude Code:
我来分析这个问题。

[创建 Issue #2: 修复登录超时问题]

**问题分析：**
1. 检查后端日志
2. 分析数据库查询
3. 检查网络请求

[读取日志文件]

发现问题：
- 数据库查询没有使用索引
- 查询时间 > 5秒

**根因：**
users 表的 email 字段没有索引，导致全表扫描

**修复方案：**
1. 添加 email 字段索引
2. 优化查询语句
3. 添加查询超时设置

[实现修复]
[编写测试]
[验证修复]

✅ 修复完成，登录时间从 5秒降低到 0.2秒

你: "/commit"

Claude Code:
fix: 修复登录超时问题 (#2)

- 为 users.email 添加索引
- 优化登录查询语句
- 添加查询超时设置
- 性能提升 25倍

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```

---

## 示例 3：代码评审

### 完整对话流程

```
你: "帮我评审 PR #3，检查代码质量、安全性和性能"

Claude Code:
我来评审这个 PR。

[读取 PR 变更]

**代码质量检查：**
✅ 代码符合规范
✅ 命名清晰
✅ 函数职责单一
⚠️ 发现问题：某些函数缺少注释

**安全性检查：**
✅ 输入验证完善
✅ SQL 注入防护
❌ 发现问题：密码未加密存储

**性能检查：**
✅ 无 N+1 查询
⚠️ 发现问题：可以添加缓存优化

**测试检查：**
✅ 单元测试完整
✅ 覆盖率 82%
✅ 所有测试通过

**评审意见：**

1. 【严重】密码必须加密存储
   位置: backend/app/routers/auth.py:45
   建议: 使用 bcrypt 加密

2. 【建议】添加函数注释
   位置: backend/app/services/user.py:23
   
3. 【优化】添加缓存
   位置: backend/app/routers/profile.py:67
   建议: 使用 Redis 缓存用户信息

**评审结论：**
需要修改后再评审（主要是密码加密问题）
```

---

## 示例 4：重构代码

### 完整对话流程

```
你: "backend/app/routers/ 目录下的代码有很多重复，帮我重构"

Claude Code:
我来分析并重构代码。

[扫描目录]
[分析代码]

**发现的问题：**
1. 认证逻辑重复出现在多个路由
2. 错误处理代码重复
3. 响应格式不统一

**重构方案：**
1. 提取公共认证装饰器
2. 统一错误处理中间件
3. 标准化响应格式

[实现重构]

**重构结果：**
- 删除重复代码 300+ 行
- 提取公共模块 3 个
- 代码可维护性提升

[运行测试]
✅ 所有测试通过
✅ 功能无变化

你: "/simplify"

Claude Code:
[进一步优化代码]
- 简化复杂函数
- 优化导入语句
- 移除未使用的代码

✅ 优化完成
```

---

## 示例 5：添加新的测试

### 完整对话流程

```
你: "为 backend/app/services/mbti.py 添加完整的单元测试"

Claude Code:
我来为 MBTI 服务添加测试。

[读取源代码]
[分析功能]

**测试计划：**
1. 测试问题生成
2. 测试答案验证
3. 测试结果计算
4. 测试边界情况
5. 测试异常处理

[编写测试代码]

**测试用例：**
- test_generate_questions() - 测试问题生成
- test_validate_answer() - 测试答案验证
- test_calculate_result() - 测试结果计算
- test_invalid_input() - 测试无效输入
- test_edge_cases() - 测试边界情况

[运行测试]
✅ 15 个测试全部通过
✅ 覆盖率: 92%

测试报告已生成到 backend/tests/test_mbti.py
```

---

## 示例 6：生成文档

### 完整对话流程

```
你: "为 backend/app/routers/admin.py 生成 API 文档"

Claude Code:
我来生成 API 文档。

[读取代码]
[分析接口]

**API 文档：**

### 管理员接口

#### 1. 获取用户列表
```
GET /api/admin/users
```

**请求参数：**
- page: 页码（默认 1）
- size: 每页数量（默认 20）
- search: 搜索关键词（可选）

**响应示例：**
```json
{
  "total": 100,
  "users": [
    {
      "id": 1,
      "username": "user1",
      "email": "user1@example.com"
    }
  ]
}
```

[生成完整文档到 Docs/api/admin-api.md]
```

---

## 使用技巧总结

### 1. 明确描述需求
```
❌ "帮我改一下代码"
✅ "优化 backend/app/services/user.py 中的查询性能，添加缓存"
```

### 2. 引用具体文件和 Issue
```
✅ "根据 Issue #5 和 Docs/03-architecture/xxx.md 实现功能"
✅ "修复 backend/app/routers/auth.py:45 的安全问题"
```

### 3. 分阶段进行
```
✅ 先方案论证 → 再需求分析 → 然后架构设计 → 最后实现
```

### 4. 使用 Claude Code 的特殊命令
```
/commit    - 生成提交信息
/simplify  - 优化代码
```

### 5. 让 Claude 记住项目规范
```
"记住：本项目使用 Python FastAPI，测试覆盖率必须 > 80%"
```

---

## 常见场景快速参考

| 场景 | 命令示例 |
|------|---------|
| 开发新功能 | "我要添加 [功能]，先分析技术方案" |
| 修复 Bug | "分析并修复 Issue #X 中的问题" |
| 代码评审 | "帮我评审 PR #X" |
| 重构代码 | "重构 [目录/文件]，消除重复代码" |
| 添加测试 | "为 [文件] 添加单元测试" |
| 生成文档 | "为 [模块] 生成 API 文档" |
| 性能优化 | "优化 [功能] 的性能" |
| 安全检查 | "检查 [代码] 的安全问题" |

---

现在你已经了解如何使用 Claude Code 进行完整的开发工作流了！🚀

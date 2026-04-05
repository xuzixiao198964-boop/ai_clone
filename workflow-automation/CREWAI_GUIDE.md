# CrewAI 完整开发工作流配置

## 安装

```bash
pip install crewai crewai-tools anthropic
```

## 配置文件

创建 `.env` 文件：
```
ANTHROPIC_API_KEY=你的Claude API Key
GITHUB_TOKEN=你的GitHub Token
```

## 完整工作流实现

```python
from crewai import Agent, Task, Crew, Process
from crewai_tools import FileWriterTool, GithubSearchTool
from anthropic import Anthropic
import os

# 初始化工具
file_writer = FileWriterTool()
github_tool = GithubSearchTool()

# 定义 Agents

# 1. 架构师 Agent
architect = Agent(
    role='技术架构师',
    goal='分析需求并设计技术方案和系统架构',
    backstory="""你是一位经验丰富的技术架构师，擅长分析业务需求，
    设计可扩展、高性能的系统架构。你会对比多种技术方案，
    给出最优推荐。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 2. 需求分析师 Agent
requirements_analyst = Agent(
    role='需求分析师',
    goal='编写详细的需求文档和验收标准',
    backstory="""你是一位专业的需求分析师，擅长将业务需求转化为
    清晰的功能需求和非功能需求，并定义明确的验收标准。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 3. 开发工程师 Agent
developer = Agent(
    role='全栈开发工程师',
    goal='根据设计文档实现高质量的代码',
    backstory="""你是一位全栈开发工程师，精通 Python、TypeScript、
    React 等技术栈。你编写的代码遵循最佳实践，注重代码质量和可维护性。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 4. 测试工程师 Agent
tester = Agent(
    role='测试工程师',
    goal='编写全面的测试用例并确保代码质量',
    backstory="""你是一位专业的测试工程师，擅长编写单元测试、
    集成测试和端到端测试。你确保测试覆盖率达到 80% 以上。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 5. 运维工程师 Agent
devops = Agent(
    role='DevOps 工程师',
    goal='负责应用部署和运维',
    backstory="""你是一位 DevOps 工程师，擅长容器化部署、CI/CD 配置、
    服务器管理和监控告警。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 6. 评审专家 Agent
reviewer = Agent(
    role='技术评审专家',
    goal='评审文档和代码质量',
    backstory="""你是一位资深的技术评审专家，能够发现设计缺陷、
    代码问题和潜在风险。""",
    verbose=True,
    allow_delegation=False,
    llm='claude-sonnet-4-6'
)

# 定义任务流程

def create_development_workflow(feature_description):
    """创建完整的开发工作流"""
    
    # 任务 1: 方案论证
    task_proposal = Task(
        description=f"""
        分析以下功能需求，提供技术方案论证：
        {feature_description}
        
        要求：
        1. 分析至少 3 种技术方案
        2. 对比各方案的优缺点
        3. 推荐最优方案并说明理由
        4. 评估技术风险
        5. 输出 Markdown 格式文档
        """,
        agent=architect,
        expected_output="完整的技术方案论证文档"
    )
    
    # 任务 2: 需求编写
    task_requirements = Task(
        description="""
        基于技术方案，编写详细的需求文档。
        
        要求：
        1. 功能需求列表
        2. 非功能需求（性能、安全、可用性）
        3. 用户故事
        4. 验收标准
        5. 输出 Markdown 格式文档
        """,
        agent=requirements_analyst,
        expected_output="完整的需求规格说明书",
        context=[task_proposal]
    )
    
    # 任务 3: 需求评审
    task_requirements_review = Task(
        description="""
        评审需求文档的完整性和合理性。
        
        检查项：
        1. 需求是否清晰明确
        2. 验收标准是否可测试
        3. 是否有遗漏或冲突
        4. 优先级是否合理
        
        输出评审意见和修改建议。
        """,
        agent=reviewer,
        expected_output="需求评审报告",
        context=[task_requirements]
    )
    
    # 任务 4: 架构设计
    task_architecture = Task(
        description="""
        基于需求文档，设计系统架构。
        
        要求：
        1. 系统架构图（Mermaid 格式）
        2. 技术栈选型说明
        3. 数据库设计（表结构、索引）
        4. API 接口设计
        5. 安全性设计
        6. 性能优化方案
        7. 输出 Markdown 格式文档
        """,
        agent=architect,
        expected_output="完整的架构设计文档",
        context=[task_requirements, task_requirements_review]
    )
    
    # 任务 5: 架构评审
    task_architecture_review = Task(
        description="""
        评审架构设计的合理性和可行性。
        
        检查项：
        1. 架构是否满足需求
        2. 技术选型是否合理
        3. 是否考虑了扩展性
        4. 是否有性能瓶颈
        5. 安全性是否充分
        
        输出评审意见和修改建议。
        """,
        agent=reviewer,
        expected_output="架构评审报告",
        context=[task_architecture]
    )
    
    # 任务 6: 详细设计
    task_detailed_design = Task(
        description="""
        基于架构设计，编写详细设计文档。
        
        要求：
        1. 类图和序列图
        2. 接口定义（输入输出、错误码）
        3. 数据结构设计
        4. 算法设计
        5. 错误处理策略
        6. 输出 Markdown 格式文档
        """,
        agent=architect,
        expected_output="完整的详细设计文档",
        context=[task_architecture, task_architecture_review]
    )
    
    # 任务 7: 后端代码实现
    task_backend_code = Task(
        description="""
        根据详细设计，实现后端代码。
        
        要求：
        1. 使用 Python + FastAPI
        2. 遵循 PEP 8 规范
        3. 添加类型注解
        4. 编写 docstring
        5. 实现所有 API 接口
        6. 实现数据库模型
        7. 实现业务逻辑
        
        输出完整的后端代码文件。
        """,
        agent=developer,
        expected_output="后端代码文件",
        context=[task_detailed_design]
    )
    
    # 任务 8: 前端代码实现
    task_frontend_code = Task(
        description="""
        根据详细设计，实现前端代码。
        
        要求：
        1. 使用 React + TypeScript
        2. 遵循 ESLint 规范
        3. 使用函数式组件和 Hooks
        4. 实现所有页面和组件
        5. 集成 API 调用
        6. 添加错误处理
        
        输出完整的前端代码文件。
        """,
        agent=developer,
        expected_output="前端代码文件",
        context=[task_detailed_design]
    )
    
    # 任务 9: 单元测试
    task_unit_tests = Task(
        description="""
        为后端和前端代码编写单元测试。
        
        要求：
        1. 后端使用 Pytest
        2. 前端使用 Vitest
        3. 测试覆盖率 > 80%
        4. 测试正常流程和异常情况
        5. 使用 Mock 隔离依赖
        
        输出完整的测试代码文件。
        """,
        agent=tester,
        expected_output="单元测试代码",
        context=[task_backend_code, task_frontend_code]
    )
    
    # 任务 10: 集成测试
    task_integration_tests = Task(
        description="""
        编写端到端集成测试。
        
        要求：
        1. 测试完整的用户流程
        2. 测试 API 集成
        3. 测试数据库交互
        4. 测试错误处理
        
        输出集成测试代码和测试报告。
        """,
        agent=tester,
        expected_output="集成测试代码和报告",
        context=[task_backend_code, task_frontend_code, task_unit_tests]
    )
    
    # 任务 11: 部署配置
    task_deployment = Task(
        description="""
        创建部署配置和脚本。
        
        要求：
        1. 编写 Dockerfile
        2. 编写 docker-compose.yml
        3. 配置 CI/CD (GitHub Actions)
        4. 编写部署文档
        5. 配置环境变量
        6. 配置监控和日志
        
        输出完整的部署配置文件。
        """,
        agent=devops,
        expected_output="部署配置文件和文档",
        context=[task_backend_code, task_frontend_code]
    )
    
    # 创建 Crew
    crew = Crew(
        agents=[
            architect,
            requirements_analyst,
            reviewer,
            developer,
            tester,
            devops
        ],
        tasks=[
            task_proposal,
            task_requirements,
            task_requirements_review,
            task_architecture,
            task_architecture_review,
            task_detailed_design,
            task_backend_code,
            task_frontend_code,
            task_unit_tests,
            task_integration_tests,
            task_deployment
        ],
        process=Process.sequential,  # 顺序执行
        verbose=True
    )
    
    return crew

# 主函数
def main():
    # 用户输入
    feature_description = input("请描述你要开发的功能：")
    
    print("\n🚀 启动完整开发工作流...")
    print("=" * 50)
    
    # 创建工作流
    crew = create_development_workflow(feature_description)
    
    # 执行工作流
    result = crew.kickoff()
    
    print("\n✅ 工作流执行完成！")
    print("=" * 50)
    print(result)
    
    # 保存结果到文件
    with open('workflow_result.txt', 'w', encoding='utf-8') as f:
        f.write(str(result))
    
    print("\n📄 结果已保存到 workflow_result.txt")

if __name__ == "__main__":
    main()
```

## 使用方式

```bash
# 安装依赖
pip install crewai crewai-tools anthropic

# 配置环境变量
export ANTHROPIC_API_KEY=你的API Key

# 运行
python crew_workflow.py
```

## 输入示例

```
请描述你要开发的功能：添加用户头像上传功能，支持图片裁剪和云存储
```

## 自动完成的步骤

```
1. ✅ 方案论证（架构师）
2. ✅ 需求编写（需求分析师）
3. ✅ 需求评审（评审专家）
4. ✅ 架构设计（架构师）
5. ✅ 架构评审（评审专家）
6. ✅ 详细设计（架构师）
7. ✅ 后端代码实现（开发工程师）
8. ✅ 前端代码实现（开发工程师）
9. ✅ 单元测试（测试工程师）
10. ✅ 集成测试（测试工程师）
11. ✅ 部署配置（DevOps 工程师）
```

## 执行时间

- 预计：15-30 分钟（取决于功能复杂度）
- 完全自动化，无需人工干预

## 输出文件

```
Docs/
├── 01-ideation/功能名-proposal.md
├── 02-requirements/功能名-requirements.md
├── 03-architecture/功能名-architecture.md
├── 04-detailed-design/功能名-design.md
backend/
├── app/routers/新功能.py
├── app/services/新功能.py
├── tests/test_新功能.py
frontend/
├── src/pages/新功能/
├── src/components/新功能/
├── src/tests/新功能.test.tsx
deployment/
├── Dockerfile
├── docker-compose.yml
├── .github/workflows/deploy.yml
```

## 优势

- ✅ 零交互 - 一次输入，全自动完成
- ✅ 多 Agent 协作 - 不同角色专注不同任务
- ✅ 完整流程 - 从方案到部署全覆盖
- ✅ 质量保证 - 内置评审环节
- ✅ 可扩展 - 轻松添加新的 Agent 和任务

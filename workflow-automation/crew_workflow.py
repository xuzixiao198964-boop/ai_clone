"""
AIClone 完整开发工作流 - CrewAI 实现
支持从方案论证到部署的完整自动化流程
"""

from crewai import Agent, Task, Crew, Process
from crewai_tools import FileWriterTool, DirectoryReadTool
import os
from datetime import datetime
import json

class AICloneWorkflow:
    """完整的软件开发工作流"""

    def __init__(self, project_path="/d/work/AIClone"):
        self.project_path = project_path
        self.file_writer = FileWriterTool()
        self.dir_reader = DirectoryReadTool()

        # 配置 Claude API
        os.environ['OPENAI_API_KEY'] = 'sk-ant-dummy'  # CrewAI 需要但不使用
        os.environ['OPENAI_MODEL_NAME'] = 'claude-sonnet-4-6'

        self.setup_agents()

    def setup_agents(self):
        """初始化所有 Agent"""

        # 1. 技术架构师
        self.architect = Agent(
            role='技术架构师',
            goal='分析需求并设计技术方案和系统架构',
            backstory="""你是一位经验丰富的技术架构师，擅长：
            - 分析业务需求，设计可扩展的系统架构
            - 对比多种技术方案，给出最优推荐
            - 考虑性能、安全、可维护性等多方面因素
            - 使用 Mermaid 绘制架构图

            你的输出必须是完整的 Markdown 文档。""",
            verbose=True,
            allow_delegation=False
        )

        # 2. 需求分析师
        self.requirements_analyst = Agent(
            role='需求分析师',
            goal='编写详细的需求文档和验收标准',
            backstory="""你是一位专业的需求分析师，擅长：
            - 将业务需求转化为清晰的功能需求
            - 定义明确的验收标准
            - 编写用户故事
            - 识别非功能需求（性能、安全、可用性）

            你的输出必须是完整的 Markdown 文档。""",
            verbose=True,
            allow_delegation=False
        )

        # 3. 评审专家
        self.reviewer = Agent(
            role='技术评审专家',
            goal='评审文档和代码质量，发现潜在问题',
            backstory="""你是一位资深的技术评审专家，擅长：
            - 发现设计缺陷和潜在风险
            - 检查文档完整性和一致性
            - 评估代码质量和安全性
            - 提供建设性的改进建议

            你的输出必须包含具体的问题和改进建议。""",
            verbose=True,
            allow_delegation=False
        )

        # 4. 全栈开发工程师
        self.developer = Agent(
            role='全栈开发工程师',
            goal='实现高质量的后端和前端代码',
            backstory="""你是一位全栈开发工程师，擅长：
            - Python + FastAPI 后端开发
            - React + TypeScript 前端开发
            - 编写清晰、可维护的代码
            - 遵循最佳实践和代码规范

            你的输出必须是完整可运行的代码文件。""",
            verbose=True,
            allow_delegation=False
        )

        # 5. 测试工程师
        self.tester = Agent(
            role='测试工程师',
            goal='编写全面的测试用例，确保代码质量',
            backstory="""你是一位专业的测试工程师，擅长：
            - 编写单元测试（Pytest、Vitest）
            - 编写集成测试和端到端测试
            - 确保测试覆盖率 > 80%
            - 测试边界情况和异常处理

            你的输出必须是完整的测试代码。""",
            verbose=True,
            allow_delegation=False
        )

        # 6. DevOps 工程师
        self.devops = Agent(
            role='DevOps 工程师',
            goal='负责应用部署、CI/CD 和运维',
            backstory="""你是一位 DevOps 工程师，擅长：
            - Docker 容器化部署
            - CI/CD 配置（GitHub Actions）
            - 服务器配置和管理
            - 监控和日志配置

            你的输出必须是完整的部署配置文件。""",
            verbose=True,
            allow_delegation=False
        )

    def create_tasks(self, feature_name, feature_description):
        """创建完整的任务流程"""

        tasks = []

        # 任务 1: 方案论证
        tasks.append(Task(
            description=f"""
            分析以下功能需求，提供技术方案论证：

            功能名称：{feature_name}
            功能描述：{feature_description}

            要求：
            1. 分析至少 3 种技术方案
            2. 对比各方案的优缺点（性能、成本、复杂度、可维护性）
            3. 推荐最优方案并详细说明理由
            4. 评估技术风险和应对措施
            5. 估算开发工作量

            输出格式：完整的 Markdown 文档
            保存路径：Docs/01-ideation/{feature_name}-proposal.md
            """,
            agent=self.architect,
            expected_output="技术方案论证文档（Markdown 格式）"
        ))

        # 任务 2: 需求编写
        tasks.append(Task(
            description=f"""
            基于技术方案，编写详细的需求文档。

            要求：
            1. 功能需求列表（每个需求有唯一编号）
            2. 非功能需求：
               - 性能要求（响应时间、并发量）
               - 安全要求（认证、授权、数据加密）
               - 可用性要求（SLA、容错）
            3. 用户故事（作为...我想要...以便...）
            4. 验收标准（可测试、可量化）
            5. 依赖关系和约束条件

            输出格式：完整的 Markdown 文档
            保存路径：Docs/02-requirements/{feature_name}-requirements.md
            """,
            agent=self.requirements_analyst,
            expected_output="需求规格说明书（Markdown 格式）",
            context=[tasks[0]] if tasks else []
        ))

        # 任务 3: 需求评审
        tasks.append(Task(
            description=f"""
            评审需求文档的完整性和合理性。

            检查项：
            1. 需求描述是否清晰明确，无歧义
            2. 验收标准是否可测试、可量化
            3. 是否有遗漏的需求或功能
            4. 需求之间是否有冲突
            5. 优先级划分是否合理
            6. 非功能需求是否充分考虑

            输出格式：
            - 评审结论（通过/有条件通过/不通过）
            - 发现的问题列表
            - 改进建议

            保存路径：Docs/02-requirements/{feature_name}-requirements-review.md
            """,
            agent=self.reviewer,
            expected_output="需求评审报告",
            context=[tasks[1]] if len(tasks) > 1 else []
        ))

        # 任务 4: 架构设计
        tasks.append(Task(
            description=f"""
            基于需求文档，设计系统架构。

            要求：
            1. 系统架构图（使用 Mermaid 语法）
            2. 技术栈选型说明：
               - 后端框架、数据库、缓存
               - 前端框架、状态管理
               - 第三方服务
            3. 数据库设计：
               - 表结构（字段、类型、约束）
               - 索引设计
               - 关系图
            4. API 接口设计：
               - 接口列表（方法、路径、参数）
               - 请求/响应格式
               - 错误码定义
            5. 安全性设计：
               - 认证授权方案
               - 数据加密
               - 防护措施（SQL注入、XSS等）
            6. 性能优化方案：
               - 缓存策略
               - 数据库优化
               - 前端优化

            输出格式：完整的 Markdown 文档
            保存路径：Docs/03-architecture/{feature_name}-architecture.md
            """,
            agent=self.architect,
            expected_output="系统架构设计文档（Markdown 格式）",
            context=[tasks[1], tasks[2]] if len(tasks) > 2 else []
        ))

        # 任务 5: 架构评审
        tasks.append(Task(
            description=f"""
            评审架构设计的合理性和可行性。

            检查项：
            1. 架构是否满足所有功能需求和非功能需求
            2. 技术选型是否合理，是否有更好的替代方案
            3. 是否考虑了系统的可扩展性和可维护性
            4. 是否有性能瓶颈或单点故障
            5. 安全性设计是否充分
            6. 数据库设计是否合理（范式、索引）
            7. API 设计是否符合 RESTful 规范

            输出格式：
            - 评审结论（通过/有条件通过/不通过）
            - 发现的问题列表
            - 改进建议

            保存路径：Docs/03-architecture/{feature_name}-architecture-review.md
            """,
            agent=self.reviewer,
            expected_output="架构评审报告",
            context=[tasks[3]] if len(tasks) > 3 else []
        ))

        # 任务 6: 详细设计
        tasks.append(Task(
            description=f"""
            基于架构设计，编写详细设计文档。

            要求：
            1. 类图（使用 Mermaid 语法）
            2. 序列图（关键流程）
            3. 接口详细定义：
               - 输入参数（类型、验证规则）
               - 输出格式（成功、失败）
               - 错误处理
            4. 数据结构设计
            5. 算法设计（如有复杂算法）
            6. 状态机设计（如有状态流转）
            7. 错误处理策略

            输出格式：完整的 Markdown 文档
            保存路径：Docs/04-detailed-design/{feature_name}-design.md
            """,
            agent=self.architect,
            expected_output="详细设计文档（Markdown 格式）",
            context=[tasks[3], tasks[4]] if len(tasks) > 4 else []
        ))

        # 任务 7: 后端代码实现
        tasks.append(Task(
            description=f"""
            根据详细设计，实现后端代码。

            项目信息：
            - 技术栈：Python + FastAPI
            - 数据库：PostgreSQL
            - 项目路径：{self.project_path}/backend

            要求：
            1. 创建路由文件：backend/app/routers/{feature_name}.py
            2. 创建服务文件：backend/app/services/{feature_name}.py
            3. 创建数据模型：backend/app/models.py（添加新模型）
            4. 创建 Schema：backend/app/schemas.py（添加新 Schema）
            5. 遵循 PEP 8 规范
            6. 添加类型注解
            7. 编写完整的 docstring
            8. 实现所有 API 接口
            9. 实现业务逻辑
            10. 添加错误处理
            11. 添加日志记录

            代码规范：
            - 使用 async/await
            - 使用依赖注入
            - 统一错误处理
            - 参数验证

            输出：完整的 Python 代码文件
            """,
            agent=self.developer,
            expected_output="后端代码文件（Python）",
            context=[tasks[5]] if len(tasks) > 5 else []
        ))

        # 任务 8: 前端代码实现
        tasks.append(Task(
            description=f"""
            根据详细设计，实现前端代码。

            项目信息：
            - 技术栈：React + TypeScript + Vite
            - 项目路径：{self.project_path}/frontend

            要求：
            1. 创建页面组件：frontend/src/pages/{feature_name}/
            2. 创建子组件：frontend/src/components/{feature_name}/
            3. 创建 API 客户端：frontend/src/api/{feature_name}.ts
            4. 遵循 ESLint 规范
            5. 使用 TypeScript 类型定义
            6. 使用函数式组件和 Hooks
            7. 实现所有页面和组件
            8. 集成 API 调用
            9. 添加错误处理
            10. 添加加载状态
            11. 响应式设计

            代码规范：
            - 使用 React Query 管理数据
            - 使用 React Router 路由
            - 统一错误处理
            - 表单验证

            输出：完整的 TypeScript/React 代码文件
            """,
            agent=self.developer,
            expected_output="前端代码文件（TypeScript/React）",
            context=[tasks[5]] if len(tasks) > 5 else []
        ))

        # 任务 9: 单元测试
        tasks.append(Task(
            description=f"""
            为后端和前端代码编写单元测试。

            后端测试要求：
            1. 创建测试文件：backend/tests/test_{feature_name}.py
            2. 使用 Pytest 框架
            3. 测试所有 API 接口
            4. 测试业务逻辑
            5. 测试边界情况
            6. 测试异常处理
            7. 使用 Mock 隔离数据库
            8. 测试覆盖率 > 80%

            前端测试要求：
            1. 创建测试文件：frontend/src/pages/{feature_name}/*.test.tsx
            2. 使用 Vitest + React Testing Library
            3. 测试组件渲染
            4. 测试用户交互
            5. 测试 API 调用（Mock）
            6. 测试错误处理
            7. 测试覆盖率 > 80%

            输出：完整的测试代码文件
            """,
            agent=self.tester,
            expected_output="单元测试代码（Pytest/Vitest）",
            context=[tasks[6], tasks[7]] if len(tasks) > 7 else []
        ))

        # 任务 10: 集成测试
        tasks.append(Task(
            description=f"""
            编写端到端集成测试。

            要求：
            1. 创建测试文件：tests/integration/test_{feature_name}_integration.py
            2. 测试完整的用户流程
            3. 测试前后端集成
            4. 测试数据库交互
            5. 测试第三方服务集成
            6. 测试错误处理和恢复
            7. 生成测试报告

            测试场景：
            - 正常流程测试
            - 异常流程测试
            - 并发测试
            - 性能测试

            输出：集成测试代码和测试报告
            """,
            agent=self.tester,
            expected_output="集成测试代码和报告",
            context=[tasks[6], tasks[7], tasks[8]] if len(tasks) > 8 else []
        ))

        # 任务 11: 部署配置
        tasks.append(Task(
            description=f"""
            创建部署配置和 CI/CD 流程。

            要求：
            1. 创建 Dockerfile：
               - backend/Dockerfile
               - frontend/Dockerfile
            2. 创建 docker-compose.yml（包含所有服务）
            3. 创建 GitHub Actions 配置：
               - .github/workflows/ci.yml（测试）
               - .github/workflows/deploy.yml（部署）
            4. 创建部署文档：
               - Docs/06-deployment/{feature_name}-deployment.md
            5. 配置环境变量模板：
               - .env.example
            6. 创建部署脚本：
               - deploy.sh
            7. 配置监控和日志：
               - 日志收集配置
               - 监控告警配置

            部署目标：
            - 开发环境
            - 测试环境
            - 生产环境

            输出：完整的部署配置文件和文档
            """,
            agent=self.devops,
            expected_output="部署配置文件和文档",
            context=[tasks[6], tasks[7]] if len(tasks) > 7 else []
        ))

        return tasks

    def run(self, feature_name, feature_description):
        """执行完整的开发工作流"""

        print(f"\n{'='*60}")
        print(f"🚀 启动完整开发工作流")
        print(f"{'='*60}")
        print(f"功能名称：{feature_name}")
        print(f"功能描述：{feature_description}")
        print(f"开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        # 创建任务
        tasks = self.create_tasks(feature_name, feature_description)

        # 创建 Crew
        crew = Crew(
            agents=[
                self.architect,
                self.requirements_analyst,
                self.reviewer,
                self.developer,
                self.tester,
                self.devops
            ],
            tasks=tasks,
            process=Process.sequential,
            verbose=True
        )

        # 执行工作流
        try:
            result = crew.kickoff()

            print(f"\n{'='*60}")
            print(f"✅ 工作流执行完成！")
            print(f"{'='*60}")
            print(f"完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}\n")

            # 保存结果
            result_file = f"workflow_result_{feature_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'feature_name': feature_name,
                    'feature_description': feature_description,
                    'result': str(result),
                    'timestamp': datetime.now().isoformat()
                }, f, ensure_ascii=False, indent=2)

            print(f"📄 结果已保存到：{result_file}\n")

            return result

        except Exception as e:
            print(f"\n❌ 工作流执行失败：{str(e)}\n")
            raise

def main():
    """主函数"""
    print("\n" + "="*60)
    print("🤖 AIClone 完整开发工作流")
    print("="*60)
    print("支持从方案论证到部署的完整自动化流程")
    print("="*60 + "\n")

    # 用户输入
    feature_name = input("请输入功能名称（英文，用于文件命名）：").strip()
    feature_description = input("请描述功能需求：").strip()

    if not feature_name or not feature_description:
        print("❌ 功能名称和描述不能为空！")
        return

    # 创建工作流
    workflow = AICloneWorkflow()

    # 执行工作流
    workflow.run(feature_name, feature_description)

if __name__ == "__main__":
    main()

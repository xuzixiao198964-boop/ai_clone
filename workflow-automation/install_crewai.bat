@echo off
chcp 65001 >nul
echo 🚀 安装 CrewAI 完整开发工作流
echo ==================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装，请先安装 Python 3.10+
    pause
    exit /b 1
)

echo ✅ Python 环境检查通过
echo.

REM 安装依赖
echo 📦 安装依赖包...
pip install crewai crewai-tools anthropic python-dotenv

if errorlevel 0 (
    echo ✅ 依赖安装成功
    echo.

    REM 创建 .env 文件
    if not exist .env (
        echo 📝 创建配置文件...
        (
            echo # Claude API 配置
            echo ANTHROPIC_API_KEY=你的Claude_API_Key
            echo.
            echo # GitHub 配置
            echo GITHUB_TOKEN=你的GitHub_Token
            echo.
            echo # 项目配置
            echo PROJECT_PATH=D:\work\AIClone
        ) > .env
        echo ✅ 配置文件已创建：.env
        echo.
        echo ⚠️  请编辑 .env 文件，填入你的 API Key
    )

    echo 📚 下一步：
    echo    1. 编辑 .env 文件，填入 API Key
    echo    2. 运行：python crew_workflow.py
    echo.
    echo 📖 详细文档：CREWAI_GUIDE.md
    echo.
) else (
    echo ❌ 依赖安装失败
    pause
    exit /b 1
)

pause

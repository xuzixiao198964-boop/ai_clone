#!/bin/bash

echo "🚀 启动 AIClone 工作流自动化系统"
echo "=================================="
echo ""

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

# 检查 Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

echo "✅ Docker 环境检查通过"
echo ""

# 启动 n8n
echo "📦 启动 n8n..."
cd "$(dirname "$0")"
docker-compose -f docker-compose.n8n.yml up -d

if [ $? -eq 0 ]; then
    echo "✅ n8n 启动成功"
    echo ""
    echo "🌐 访问地址："
    echo "   n8n 管理界面: http://localhost:5678"
    echo "   用户名: admin"
    echo "   密码: changeme123"
    echo ""
    echo "📝 下一步："
    echo "   1. 访问 http://localhost:5678 登录 n8n"
    echo "   2. 配置 Claude API 和 GitHub 凭证"
    echo "   3. 导入工作流: workflows/01-new-feature-workflow.json"
    echo "   4. 打开 web-interface.html 开始使用"
    echo ""
    echo "📚 详细文档: N8N_GUIDE.md"
else
    echo "❌ n8n 启动失败"
    exit 1
fi

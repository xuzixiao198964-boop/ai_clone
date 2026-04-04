#!/bin/bash
# 手动部署引导流程修复

# 1. 上传文件到服务器
scp D:/work/AIClone/frontend/src/pages/Onboarding/Onboarding.tsx root@67.209.191.197:/tmp/

# 2. SSH到服务器执行命令
ssh root@67.209.191.197 << 'EOF'
# 复制到容器
docker cp /tmp/Onboarding.tsx backend-frontend-1:/app/src/pages/Onboarding/Onboarding.tsx

# 重新构建前端
cd /opt/aiclone/backend
docker compose up -d --build frontend

echo "部署完成！"
EOF

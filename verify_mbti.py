import paramiko
import sys
import io

# 设置输出编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HOST = '67.209.191.197'
USERNAME = 'root'
PASSWORD = 'HgzZUEe7HUh8'

print('=== 验证 MBTI 功能部署 ===\n')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=22, username=USERNAME, password=PASSWORD, timeout=30)

commands = [
    ('检查MBTI路由文件', 'ls -lh /opt/aiclone/backend/app/routers/mbti.py'),
    ('检查MBTI服务文件', 'ls -lh /opt/aiclone/backend/app/services/mbti.py'),
    ('检查MBTITest组件', 'ls -lh /opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx'),
    ('检查路由注册', 'grep -n "mbti" /opt/aiclone/backend/app/routers/__init__.py'),
    ('检查容器运行状态', 'docker ps --format "table {{.Names}}\\t{{.Status}}\\t{{.Ports}}" | grep -E "NAME|backend"'),
    ('测试后端API路由', 'cd /opt/aiclone/backend && docker compose exec -T app python -c "from app.routers import all_routers; print([r.prefix for r in all_routers])" 2>&1'),
    ('查看应用日志', 'cd /opt/aiclone/backend && docker compose logs app --tail 30 | grep -E "(Started|Application|mbti|ERROR)" || echo "No relevant logs"'),
]

for name, cmd in commands:
    print(f'>>> {name}')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
    output = stdout.read().decode('utf-8', errors='replace').strip()
    error = stderr.read().decode('utf-8', errors='replace').strip()

    if output:
        print(output[:800])
    if error and 'grep' not in error.lower():
        print(f'[ERROR] {error[:500]}')
    print()

client.close()

print('=== 验证完成 ===')
print('\n功能测试步骤:')
print('1. 访问 http://67.209.191.197/')
print('2. 注册新用户或登录现有账号')
print('3. 首次登录会自动进入 Onboarding 引导页')
print('4. 点击"开始MBTI测试"按钮')
print('5. 回答16个问题（4个维度，每个维度4题）')
print('6. 查看测试结果和MBTI类型')

import paramiko
import os
import sys

# 设置输出编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 服务器连接信息
HOST = '67.209.191.197'
PORT = 22
USERNAME = 'root'
PASSWORD = 'HgzZUEe7HUh8'

# 本地文件路径
LOCAL_TAR = r'D:\work\AIClone\project.tar.gz'
REMOTE_TAR = '/opt/aiclone/project.tar.gz'

print('=== 开始部署 MBTI 测试功能 ===\n')

# 连接服务器
print('连接服务器...')
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USERNAME, password=PASSWORD, timeout=30)
print('[OK] 连接成功\n')

# 上传文件
print('上传项目文件...')
sftp = client.open_sftp()
sftp.put(LOCAL_TAR, REMOTE_TAR)
sftp.close()
print(f'[OK] 上传完成: {os.path.getsize(LOCAL_TAR) / 1024 / 1024:.2f} MB\n')

# 执行部署命令
commands = [
    ('解压文件', 'cd /opt/aiclone && rm -rf backend/app/routers/mbti.py backend/app/services/mbti.py frontend/src/pages/Onboarding/MBTITest.tsx 2>/dev/null; tar xzf project.tar.gz && ls -la backend/app/routers/ | grep mbti'),
    ('重启后端服务', 'cd /opt/aiclone/backend && docker compose restart app'),
    ('等待服务启动', 'sleep 8'),
    ('检查容器状态', 'docker ps --filter name=backend-app --format "table {{.Names}}\\t{{.Status}}"'),
    ('检查后端日志', 'cd /opt/aiclone/backend && docker compose logs app --tail 20 | grep -E "(Started|ERROR|mbti)" || echo "No specific logs"'),
    ('重新构建前端', 'cd /opt/aiclone/backend && docker compose build frontend 2>&1 | tail -10'),
    ('重启前端服务', 'cd /opt/aiclone/backend && docker compose restart frontend'),
    ('等待前端启动', 'sleep 5'),
    ('测试健康检查', 'curl -sf http://localhost/health || echo "FAIL"'),
    ('测试MBTI接口', 'curl -sf http://localhost/api/v1/mbti/start -H "Authorization: Bearer test" 2>&1 | head -5 || echo "需要登录后测试"'),
]

for name, cmd in commands:
    print(f'>>> {name}')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=300)
    exit_code = stdout.channel.recv_exit_status()

    output = stdout.read().decode('utf-8', errors='replace').strip()
    if output:
        print(output[:1000])

    if exit_code != 0:
        error = stderr.read().decode('utf-8', errors='replace').strip()
        if error:
            print(f'[WARN] 错误: {error[:500]}')

    print()

client.close()

print('=== 部署完成 ===')
print('\n请访问以下地址测试:')
print('1. 注册/登录: http://67.209.191.197/')
print('2. 进入引导页面，体验 MBTI 测试')
print('3. MBTI 测试包含 16 个问题，分为 4 个维度')
print('4. 测试完成后会显示 MBTI 类型和性格描述')

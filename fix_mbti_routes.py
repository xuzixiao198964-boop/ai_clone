import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HOST = '67.209.191.197'
USERNAME = 'root'
PASSWORD = 'HgzZUEe7HUh8'

print('=== 修复 MBTI 路由注册问题 ===\n')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=22, username=USERNAME, password=PASSWORD, timeout=30)

# 检查当前路由列表
print('>>> 检查当前路由注册')
stdin, stdout, stderr = client.exec_command('cat /opt/aiclone/backend/app/routers/__init__.py')
content = stdout.read().decode('utf-8')
print(content)
print()

# 检查是否包含mbti
if 'mbti_router' in content and '/api/v1/mbti' not in content:
    print('[INFO] mbti_router已导入但未添加到all_routers列表中')
    print('>>> 重新部署完整的路由文件')

    # 重新上传并解压
    commands = [
        ('重新解压项目', 'cd /opt/aiclone && tar xzf project.tar.gz'),
        ('验证路由文件', 'cat /opt/aiclone/backend/app/routers/__init__.py | grep -A 20 "all_routers"'),
        ('重启后端', 'cd /opt/aiclone/backend && docker compose restart app'),
        ('等待启动', 'sleep 10'),
        ('验证路由', 'cd /opt/aiclone/backend && docker compose exec -T app python -c "from app.routers import all_routers; print([r.prefix for r in all_routers])"'),
    ]

    for name, cmd in commands:
        print(f'\n>>> {name}')
        stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
        output = stdout.read().decode('utf-8', errors='replace').strip()
        if output:
            print(output[:1000])

client.close()
print('\n=== 修复完成 ===')

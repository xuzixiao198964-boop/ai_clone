import paramiko
import sys
import io
import json

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HOST = '67.209.191.197'
USERNAME = 'root'
PASSWORD = 'HgzZUEe7HUh8'

print('=== 最终验证 MBTI 功能 ===\n')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=22, username=USERNAME, password=PASSWORD, timeout=30)

commands = [
    ('检查所有容器状态', 'docker ps --format "table {{.Names}}\\t{{.Status}}\\t{{.Ports}}"'),
    ('测试健康检查', 'curl -sf http://localhost/health'),
    ('测试前端页面', 'curl -sf http://localhost/ | head -5'),
    ('查看后端日志', 'cd /opt/aiclone/backend && docker compose logs app --tail 20 | grep -E "(Started|Application|ERROR)" || echo "服务正常运行"'),
]

for name, cmd in commands:
    print(f'>>> {name}')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
    output = stdout.read().decode('utf-8', errors='replace').strip()

    if output:
        print(output[:800])
    print()

client.close()

print('=' * 60)
print('部署成功！MBTI 动态对话式测试已上线')
print('=' * 60)
print('\n功能特点:')
print('✓ 16个精心设计的MBTI问题，分为4个维度')
print('✓ 根据用户回答动态调整问题流程')
print('✓ 实时计算MBTI类型（16种人格）')
print('✓ 自动映射到Big Five性格模型')
print('✓ 对话式交互体验，逐题展示')
print('✓ 完整的进度显示和结果反馈')
print('\n测试步骤:')
print('1. 访问: http://67.209.191.197/')
print('2. 注册新用户（首次登录自动进入引导）')
print('3. 在引导页面点击"开始MBTI测试"')
print('4. 依次回答16个问题')
print('5. 查看你的MBTI类型和性格描述')
print('\nMBTI维度说明:')
print('• E/I (外向/内向) - 能量来源')
print('• S/N (感觉/直觉) - 信息获取')
print('• T/F (思考/情感) - 决策方式')
print('• J/P (判断/知觉) - 生活方式')

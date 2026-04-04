#!/usr/bin/env python3
"""直接复制文件到容器内"""

import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USERNAME, PASSWORD)

sftp = ssh.open_sftp()

try:
    print("上传mbti.py到服务器...")
    local_file = r"D:\work\AIClone\backend\app\services\mbti.py"
    remote_file = "/tmp/mbti.py"
    sftp.put(local_file, remote_file)
    print(f"已上传到: {remote_file}")

    print("\n复制到容器内...")
    stdin, stdout, stderr = ssh.exec_command(
        "docker cp /tmp/mbti.py backend-app-1:/app/app/services/mbti.py"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))
    err = stderr.read().decode('utf-8', errors='ignore')
    if err:
        print(f"错误: {err}")

    print("\n验证容器内的代码...")
    stdin, stdout, stderr = ssh.exec_command(
        "docker exec backend-app-1 grep -n 'total_answered + 1' /app/app/services/mbti.py"
    )
    result = stdout.read().decode('utf-8', errors='ignore')
    if result:
        print(f"找到修复代码:\n{result}")
    else:
        print("警告：未找到修复代码！")

    print("\n重启容器...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose restart app"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n部署完成！")

finally:
    sftp.close()
    ssh.close()

#!/usr/bin/env python3
"""部署进度计算修复"""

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
    print("上传修复后的mbti.py...")
    local_file = r"D:\work\AIClone\backend\app\services\mbti.py"
    remote_file = "/opt/aiclone/backend/app/services/mbti.py"
    sftp.put(local_file, remote_file)
    print(f"已上传: {remote_file}")

    print("\n重启后端容器...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose restart app"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n等待容器启动...")
    import time
    time.sleep(5)

    print("\n检查容器状态...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose ps app"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n部署完成！修复内容：")
    print("- 进度计算改为 total_answered + 1，表示当前正在做第几题")

finally:
    sftp.close()
    ssh.close()

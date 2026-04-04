#!/usr/bin/env python3
"""部署引导流程修复"""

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
    print("上传Onboarding.tsx...")
    local_file = r"D:\work\AIClone\frontend\src\pages\Onboarding\Onboarding.tsx"
    remote_file = "/tmp/Onboarding.tsx"
    sftp.put(local_file, remote_file)

    print("复制到容器...")
    ssh.exec_command("docker cp /tmp/Onboarding.tsx backend-frontend-1:/app/src/pages/Onboarding/Onboarding.tsx")

    print("重新构建前端...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose up -d --build frontend"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n部署完成！")

finally:
    sftp.close()
    ssh.close()

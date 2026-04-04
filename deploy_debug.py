#!/usr/bin/env python3
"""部署调试版本"""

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
    print("上传mbti.py...")
    local_file = r"D:\work\AIClone\backend\app\services\mbti.py"
    remote_file = "/tmp/mbti.py"
    sftp.put(local_file, remote_file)

    print("复制到容器...")
    ssh.exec_command("docker cp /tmp/mbti.py backend-app-1:/app/app/services/mbti.py")

    print("重启容器...")
    ssh.exec_command("cd /opt/aiclone/backend && docker compose restart app")

    print("\n等待容器启动...")
    import time
    time.sleep(10)

    print("\n查看日志（最后50行）...")
    stdin, stdout, stderr = ssh.exec_command(
        "docker logs --tail 50 backend-app-1"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n部署完成！")

finally:
    sftp.close()
    ssh.close()

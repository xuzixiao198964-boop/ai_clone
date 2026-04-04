#!/usr/bin/env python3
"""强制重建后端容器"""

import paramiko
import time

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=30)

try:
    print("1. Uploading mbti.py to host...")
    sftp = ssh.open_sftp()
    sftp.put(
        r"D:\work\AIClone\backend\app\services\mbti.py",
        "/opt/aiclone/backend/app/services/mbti.py"
    )
    sftp.close()
    print("   Uploaded to host")

    print("\n2. Rebuilding backend with --no-cache...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose build --no-cache app"
    )

    # Read output in real-time
    for line in stdout:
        print(line.strip())

    print("\n3. Restarting backend...")
    stdin, stdout, stderr = ssh.exec_command(
        "cd /opt/aiclone/backend && docker compose up -d app"
    )
    print(stdout.read().decode('utf-8', errors='ignore'))

    print("\n4. Verifying...")
    time.sleep(3)
    stdin, stdout, stderr = ssh.exec_command(
        "docker exec backend-app-1 grep -n 'total.*24' /app/app/services/mbti.py | head -3"
    )
    result = stdout.read().decode('utf-8', errors='ignore')
    if '24' in result:
        print("   [OK] Code updated successfully!")
        print(result)
    else:
        print("   [WARN] Code may not be updated")
        print(result)

finally:
    ssh.close()

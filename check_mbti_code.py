#!/usr/bin/env python3
"""检查服务器上的mbti.py代码"""

import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USERNAME, PASSWORD)

print("检查mbti.py中的total_answered计算...")
stdin, stdout, stderr = ssh.exec_command(
    "grep -n 'total_answered' /opt/aiclone/backend/app/services/mbti.py"
)
print(stdout.read().decode('utf-8', errors='ignore'))

print("\n检查第320-340行...")
stdin, stdout, stderr = ssh.exec_command(
    "sed -n '320,340p' /opt/aiclone/backend/app/services/mbti.py"
)
print(stdout.read().decode('utf-8', errors='ignore'))

ssh.close()

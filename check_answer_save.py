#!/usr/bin/env python3
"""检查答案保存逻辑"""

import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USERNAME, PASSWORD)

print("检查submit_answer中的答案保存和下一题获取...")
stdin, stdout, stderr = ssh.exec_command(
    "sed -n '240,260p' /opt/aiclone/backend/app/services/mbti.py"
)
print(stdout.read().decode('utf-8', errors='ignore'))

ssh.close()

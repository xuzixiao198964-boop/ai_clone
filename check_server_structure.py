#!/usr/bin/env python3
"""检查服务器目录结构"""

import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, PORT, USERNAME, PASSWORD)

print("检查/opt/aiclone目录...")
stdin, stdout, stderr = ssh.exec_command("ls -la /opt/aiclone/")
print(stdout.read().decode())

print("\n检查docker-compose文件...")
stdin, stdout, stderr = ssh.exec_command("find /opt -name 'docker-compose.yml' -o -name 'compose.yml' 2>/dev/null")
print(stdout.read().decode())

print("\n检查运行中的容器...")
stdin, stdout, stderr = ssh.exec_command("docker ps --format '{{.Names}}\t{{.Status}}'")
print(stdout.read().decode())

ssh.close()

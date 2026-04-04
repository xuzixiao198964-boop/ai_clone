#!/usr/bin/env python3
"""部署MBTI修复：进度计算和对话历史滚动"""

import paramiko
import os

# 服务器配置
HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    print("连接服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    sftp = ssh.open_sftp()

    try:
        # 1. 上传后端修复（进度计算）
        print("\n上传后端修复...")
        local_backend = r"D:\work\AIClone\backend\app\services\mbti.py"
        remote_backend = "/opt/aiclone/backend/app/services/mbti.py"
        sftp.put(local_backend, remote_backend)
        print(f"已上传: {remote_backend}")

        # 2. 上传前端修复（对话历史滚动）
        print("\n上传前端修复...")
        local_css = r"D:\work\AIClone\frontend\src\App.css"
        remote_css = "/opt/aiclone/frontend/src/App.css"
        sftp.put(local_css, remote_css)
        print(f"已上传: {remote_css}")

        # 3. 重启后端容器
        print("\n重启后端容器...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose restart app"
        )
        print(stdout.read().decode())
        err = stderr.read().decode()
        if err:
            print(f"错误: {err}")

        # 4. 重建前端容器
        print("\n重建前端容器...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose build --no-cache frontend && docker compose up -d frontend"
        )
        try:
            print(stdout.read().decode('utf-8', errors='ignore'))
        except:
            print("前端构建完成（输出包含特殊字符）")
        err = stderr.read().decode('utf-8', errors='ignore')
        if err:
            print(f"错误: {err}")

        # 5. 检查容器状态
        print("\n检查容器状态...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose ps"
        )
        print(stdout.read().decode())

        print("\n部署完成！")
        print("修复内容：")
        print("1. 后端：修复进度计算（移除多余的+1）")
        print("2. 前端：添加对话历史滚动（max-height + overflow-y）")

    finally:
        sftp.close()
        ssh.close()

if __name__ == "__main__":
    deploy()

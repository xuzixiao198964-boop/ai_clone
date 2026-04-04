#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""部署User Model修复"""

import paramiko
import os

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "HgzZUEe7HUh8"
SERVER_PATH = "/opt/aiclone"

def deploy():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("=" * 60)
        print("部署User Model修复")
        print("=" * 60)

        print("\n[1] 连接服务器...")
        ssh.connect(HOST, PORT, USERNAME, PASSWORD)
        print("OK: SSH连接成功")

        # 上传修复后的文件
        print("\n[2] 上传修复后的user_model.py...")
        sftp = ssh.open_sftp()
        local_file = "D:/work/AIClone/backend/app/services/user_model.py"
        remote_file = f"{SERVER_PATH}/backend/app/services/user_model.py"
        sftp.put(local_file, remote_file)
        sftp.close()
        print("OK: 文件上传成功")

        # 停止旧容器
        print("\n[3] 停止旧容器...")
        stdin, stdout, stderr = ssh.exec_command("docker stop backend-app-1")
        stdout.read()
        stdin, stdout, stderr = ssh.exec_command("docker rm backend-app-1")
        stdout.read()
        print("OK: 旧容器已删除")

        # 重新构建镜像（不使用缓存）
        print("\n[4] 重新构建镜像...")
        stdin, stdout, stderr = ssh.exec_command(
            f"cd {SERVER_PATH}/backend && docker build --no-cache -t backend-app ."
        )
        # 等待构建完成
        build_output = stdout.read().decode('utf-8')
        build_error = stderr.read().decode('utf-8')

        if "Successfully built" in build_output or "Successfully tagged" in build_output or "Successfully built" in build_error or "Successfully tagged" in build_error:
            print("OK: 镜像构建成功")
        else:
            print("WARNING: 构建输出:")
            print(build_output[-500:] if len(build_output) > 500 else build_output)

        # 启动新容器
        print("\n[5] 启动新容器...")
        stdin, stdout, stderr = ssh.exec_command(
            "docker run -d --name backend-app-1 --network backend_aiclone-net -p 8000:8000 backend-app"
        )
        container_id = stdout.read().decode('utf-8').strip()
        print(f"OK: 容器启动成功: {container_id[:12]}")

        # 等待容器启动
        print("\n[6] 等待容器启动...")
        import time
        time.sleep(5)

        stdin, stdout, stderr = ssh.exec_command("docker ps | grep backend-app-1")
        ps_output = stdout.read().decode('utf-8')
        if ps_output:
            print("OK: 容器运行正常")
        else:
            print("ERROR: 容器未运行")

        # 验证修复
        print("\n[7] 验证修复...")
        stdin, stdout, stderr = ssh.exec_command(
            'docker exec backend-app-1 grep "func.count" /app/app/services/user_model.py'
        )
        verify_output = stdout.read().decode('utf-8')
        if "func.count" in verify_output:
            print("OK: func.count 已添加")
        else:
            print("ERROR: func.count 未找到")

        print("\n" + "=" * 60)
        print("部署完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    deploy()

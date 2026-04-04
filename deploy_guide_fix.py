#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""部署对话式引导功能修复"""

import paramiko
import sys
import time

SERVER = "67.209.191.197"
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    print("=== 部署对话式引导功能 ===\n")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("连接到服务器...")
        ssh.connect(SERVER, username=USERNAME, password=PASSWORD, timeout=10)

        # 0. 创建目录
        print("\n0. 创建目录...")
        ssh.exec_command("mkdir -p /root/backend/app/services /root/backend/app/routers")
        time.sleep(1)

        sftp = ssh.open_sftp()

        # 1. 上传服务文件
        print("\n1. 上传服务文件...")
        sftp.put(
            "backend/app/services/onboarding_guide.py",
            "/root/backend/app/services/onboarding_guide.py"
        )
        print("  [OK] onboarding_guide.py")

        # 2. 上传路由文件
        print("\n2. 上传路由文件...")
        sftp.put(
            "backend/app/routers/onboarding_guide.py",
            "/root/backend/app/routers/onboarding_guide.py"
        )
        print("  [OK] onboarding_guide.py")

        # 3. 上传更新的__init__.py
        print("\n3. 上传路由注册文件...")
        sftp.put(
            "backend/app/routers/__init__.py",
            "/root/backend/app/routers/__init__.py"
        )
        print("  [OK] __init__.py")

        sftp.close()

        # 4. 复制文件到容器
        print("\n4. 复制文件到容器...")
        commands = [
            "docker cp /root/backend/app/services/onboarding_guide.py backend-app-1:/app/app/services/",
            "docker cp /root/backend/app/routers/onboarding_guide.py backend-app-1:/app/app/routers/",
            "docker cp /root/backend/app/routers/__init__.py backend-app-1:/app/app/routers/",
        ]

        for cmd in commands:
            stdin, stdout, stderr = ssh.exec_command(cmd)
            stdout.read()
            err = stderr.read().decode()
            if err and "Error" in err:
                print(f"  [X] Error: {err}")
            else:
                print(f"  [OK] {cmd.split('/')[-1]}")

        # 5. 重启容器
        print("\n5. 重启后端容器...")
        stdin, stdout, stderr = ssh.exec_command("cd /root/backend && docker compose restart app")
        stdout.read()
        print("  [OK] 容器重启中...")

        # 6. 等待容器启动
        print("\n6. 等待容器启动...")
        time.sleep(5)

        # 7. 验证文件
        print("\n7. 验证文件...")
        stdin, stdout, stderr = ssh.exec_command("docker exec backend-app-1 ls -la /app/app/routers/onboarding_guide.py")
        result = stdout.read().decode()
        if "onboarding_guide.py" in result:
            print("  [OK] 路由文件已存在")
        else:
            print("  [X] 路由文件不存在")

        stdin, stdout, stderr = ssh.exec_command("docker exec backend-app-1 ls -la /app/app/services/onboarding_guide.py")
        result = stdout.read().decode()
        if "onboarding_guide.py" in result:
            print("  [OK] 服务文件已存在")
        else:
            print("  [X] 服务文件不存在")

        ssh.close()
        print("\n=== 部署完成 ===")

    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    deploy()

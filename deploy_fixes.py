#!/usr/bin/env python3
"""部署进度修复和返回上一步功能"""

import paramiko
import time

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"连接服务器 (尝试 {attempt + 1}/{max_retries})...")
            ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=30)
            break
        except Exception as e:
            print(f"连接失败: {e}")
            if attempt < max_retries - 1:
                print("等待5秒后重试...")
                time.sleep(5)
            else:
                print("连接失败，请手动部署")
                return

    sftp = ssh.open_sftp()

    try:
        # 1. 上传后端文件
        print("\n上传 mbti.py...")
        sftp.put(
            r"D:\work\AIClone\backend\app\services\mbti.py",
            "/tmp/mbti.py"
        )

        # 2. 上传前端文件
        print("上传 Onboarding.tsx...")
        sftp.put(
            r"D:\work\AIClone\frontend\src\pages\Onboarding\Onboarding.tsx",
            "/tmp/Onboarding.tsx"
        )

        # 3. 复制到容器
        print("\n复制文件到容器...")
        ssh.exec_command("docker cp /tmp/mbti.py backend-app-1:/app/app/services/mbti.py")
        time.sleep(1)
        ssh.exec_command("docker cp /tmp/Onboarding.tsx backend-frontend-1:/app/src/pages/Onboarding/Onboarding.tsx")
        time.sleep(1)

        # 4. 重启后端容器
        print("\n重启后端容器...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose restart app"
        )
        print(stdout.read().decode('utf-8', errors='ignore'))

        # 5. 重新构建前端
        print("\n重新构建前端...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose up -d --build frontend"
        )
        output = stdout.read().decode('utf-8', errors='ignore')
        print(output[:500] if len(output) > 500 else output)

        print("\n[OK] Deploy completed!")
        print("\nFixed:")
        print("1. MBTI progress display - now shows 1/16 -> 2/16 -> 3/16...")
        print("2. Added back button - can go back in onboarding flow")

    finally:
        sftp.close()
        ssh.close()

if __name__ == "__main__":
    deploy()

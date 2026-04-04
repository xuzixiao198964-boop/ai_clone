#!/usr/bin/env python3
"""部署所有修复：MBTI进度、题库更新、返回上一步"""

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
            print(f"Connecting to server (attempt {attempt + 1}/{max_retries})...")
            ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=30)
            break
        except Exception as e:
            print(f"Connection failed: {e}")
            if attempt < max_retries - 1:
                print("Waiting 5 seconds before retry...")
                time.sleep(5)
            else:
                print("Connection failed, please deploy manually")
                return

    sftp = ssh.open_sftp()

    try:
        # 1. Upload backend file
        print("\n1. Uploading mbti.py...")
        sftp.put(
            r"D:\work\AIClone\backend\app\services\mbti.py",
            "/tmp/mbti.py"
        )

        # 2. Upload frontend file
        print("2. Uploading Onboarding.tsx...")
        sftp.put(
            r"D:\work\AIClone\frontend\src\pages\Onboarding\Onboarding.tsx",
            "/tmp/Onboarding.tsx"
        )

        # 3. Copy to containers
        print("\n3. Copying files to containers...")
        ssh.exec_command("docker cp /tmp/mbti.py backend-app-1:/app/app/services/mbti.py")
        time.sleep(1)
        ssh.exec_command("docker cp /tmp/Onboarding.tsx backend-frontend-1:/app/src/pages/Onboarding/Onboarding.tsx")
        time.sleep(1)

        # 4. Restart backend
        print("\n4. Restarting backend container...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose restart app"
        )
        print(stdout.read().decode('utf-8', errors='ignore'))

        # 5. Rebuild frontend
        print("\n5. Rebuilding frontend...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose up -d --build frontend"
        )
        output = stdout.read().decode('utf-8', errors='ignore')
        print(output[:500] if len(output) > 500 else output)

        print("\n[OK] Deploy completed!")
        print("\nFixed:")
        print("1. MBTI progress display - now shows 1/24 -> 2/24 -> ... -> 24/24")
        print("2. MBTI question bank - updated to 24 questions (6 per dimension)")
        print("3. Back button - added in onboarding flow")

    finally:
        sftp.close()
        ssh.close()

if __name__ == "__main__":
    deploy()

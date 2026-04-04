"""
部署所有引导流程改进
"""
import paramiko
import sys
import os

SERVER = "67.209.191.197"
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    print("=== 部署引导流程改进 ===\n")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(SERVER, username=USERNAME, password=PASSWORD)
        print("已连接到服务器\n")

        sftp = ssh.open_sftp()

        # 1. 上传后端文件
        print("1. 上传后端文件...")
        backend_files = [
            ('backend/app/models.py', '/opt/aiclone/backend/app/models.py'),
            ('backend/app/services/mbti.py', '/opt/aiclone/backend/app/services/mbti.py'),
            ('backend/app/services/onboarding_guide.py', '/opt/aiclone/backend/app/services/onboarding_guide.py'),
            ('backend/app/routers/onboarding_guide.py', '/opt/aiclone/backend/app/routers/onboarding_guide.py'),
            ('backend/app/routers/__init__.py', '/opt/aiclone/backend/app/routers/__init__.py'),
        ]

        for local, remote in backend_files:
            try:
                sftp.put(local, remote)
                print(f"  上传 {local}")
            except Exception as e:
                print(f"  上传 {local} 失败: {e}")

        # 2. 上传前端文件
        print("\n2. 上传前端文件...")
        frontend_files = [
            ('frontend/src/pages/Onboarding/Onboarding.tsx', '/opt/aiclone/frontend/src/pages/Onboarding/Onboarding.tsx'),
            ('frontend/src/pages/Onboarding/GuideChat.tsx', '/opt/aiclone/frontend/src/pages/Onboarding/GuideChat.tsx'),
            ('frontend/src/App.css', '/opt/aiclone/frontend/src/App.css'),
        ]

        for local, remote in frontend_files:
            try:
                sftp.put(local, remote)
                print(f"  上传 {local}")
            except Exception as e:
                print(f"  上传 {local} 失败: {e}")

        sftp.close()

        # 3. 执行数据库迁移
        print("\n3. 执行数据库迁移...")
        migration_sql = """
ALTER TABLE users ADD COLUMN IF NOT EXISTS metadata JSONB;
UPDATE users SET metadata = '{}' WHERE metadata IS NULL;
"""
        cmd = f'docker exec backend-postgres-1 psql -U aiclone -d aiclone -c "{migration_sql}"'
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode('utf-8', errors='ignore')
        print(f"  迁移结果: {output}")

        # 4. 重建后端容器
        print("\n4. 重建后端容器...")
        cmd = 'cd /opt/aiclone/backend && docker compose up -d --build --no-cache app'
        stdin, stdout, stderr = ssh.exec_command(cmd)
        stdout.channel.recv_exit_status()
        print("  后端容器重建完成")

        # 5. 重建前端容器
        print("\n5. 重建前端容器...")
        cmd = 'cd /opt/aiclone/backend && docker compose up -d --build --no-cache frontend'
        stdin, stdout, stderr = ssh.exec_command(cmd)
        stdout.channel.recv_exit_status()
        print("  前端容器重建完成")

        # 6. 等待容器启动
        print("\n6. 等待容器启动...")
        import time
        time.sleep(10)

        # 7. 检查容器状态
        print("\n7. 检查容器状态...")
        cmd = 'cd /opt/aiclone/backend && docker compose ps'
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode('utf-8', errors='ignore')
        print(output)

        print("\n=== 部署完成 ===")
        return True

    except Exception as e:
        print(f"\n部署失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = deploy()
    sys.exit(0 if success else 1)

import paramiko
import time

# 服务器配置
HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("Connecting...")
        ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=10)
        print("Connected")

        # 上传文件
        print("\nUploading mbti.py...")
        sftp = ssh.open_sftp()
        sftp.put(
            r"D:\work\AIClone\backend\app\services\mbti.py",
            "/opt/aiclone/backend/app/services/mbti.py"
        )
        sftp.close()
        print("File uploaded")

        # 复制到容器
        print("\nCopying to container...")
        stdin, stdout, stderr = ssh.exec_command(
            "docker cp /opt/aiclone/backend/app/services/mbti.py backend-app-1:/app/app/services/mbti.py"
        )
        stdout.channel.recv_exit_status()

        # 重启容器
        print("Restarting container...")
        stdin, stdout, stderr = ssh.exec_command(
            "cd /opt/aiclone/backend && docker compose restart app"
        )
        stdout.channel.recv_exit_status()

        print("\nWaiting for container to start...")
        time.sleep(5)

        print("\nDone!")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    deploy()

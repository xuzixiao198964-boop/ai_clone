import paramiko
import os

# 服务器配置
HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

# 本地文件路径
LOCAL_FILE = r"D:\work\AIClone\frontend\src\pages\Onboarding\MBTITest.tsx"
REMOTE_FILE = "/opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx"

def deploy():
    print("连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    print("上传文件...")
    sftp = ssh.open_sftp()
    sftp.put(LOCAL_FILE, REMOTE_FILE)
    sftp.close()
    print(f"已上传 {LOCAL_FILE} -> {REMOTE_FILE}")

    print("\n重建前端容器...")
    commands = [
        "cd /opt/aiclone",
        "docker-compose stop frontend",
        "docker-compose rm -f frontend",
        "docker-compose build --no-cache frontend",
        "docker-compose up -d frontend",
        "sleep 5",
        "docker-compose ps"
    ]

    stdin, stdout, stderr = ssh.exec_command(" && ".join(commands))
    output = stdout.read().decode()
    error = stderr.read().decode()

    print("\n=== 输出 ===")
    print(output)
    if error:
        print("\n=== 错误 ===")
        print(error)

    ssh.close()
    print("\n部署完成！")

if __name__ == "__main__":
    deploy()

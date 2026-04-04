import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def hotfix():
    print("连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    commands = [
        # 复制文件到容器
        "docker cp /opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx backend-frontend-1:/app/src/pages/Onboarding/MBTITest.tsx",
        # 重启容器
        "docker restart backend-frontend-1",
        # 等待启动
        "sleep 15",
        # 检查状态
        "docker ps | grep frontend"
    ]

    for cmd in commands:
        print(f"\n> {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode()
        error = stderr.read().decode()
        if output:
            print(output)
        if error and "WARNING" not in error:
            print(f"错误: {error}")

    ssh.close()
    print("\n热修复完成！")

if __name__ == "__main__":
    hotfix()

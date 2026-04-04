import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def rebuild():
    print("连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    commands = [
        "cd /opt/aiclone",
        "docker compose stop frontend",
        "docker compose rm -f frontend",
        "docker compose build --no-cache frontend",
        "docker compose up -d frontend",
        "sleep 10",
        "docker compose ps"
    ]

    print("执行命令...")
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
    print("\n完成！")

if __name__ == "__main__":
    rebuild()

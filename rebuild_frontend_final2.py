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

    cmd = """
cd /opt/aiclone && \
docker compose stop frontend && \
docker compose rm -f frontend && \
docker compose build --no-cache frontend && \
docker compose up -d frontend && \
sleep 10 && \
docker compose ps
"""

    print("执行命令...")
    stdin, stdout, stderr = ssh.exec_command(cmd)

    print("\n=== 输出 ===")
    print(stdout.read().decode())

    error = stderr.read().decode()
    if error:
        print("\n=== 错误 ===")
        print(error)

    ssh.close()
    print("\n完成！")

if __name__ == "__main__":
    rebuild()

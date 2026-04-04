import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def check():
    print("连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    commands = [
        "docker exec backend-frontend-1 ls -la /",
        "docker exec backend-frontend-1 ls -la /usr/share/nginx/html/",
        "docker exec backend-frontend-1 find / -name 'MBTITest*' 2>/dev/null | head -5"
    ]

    for cmd in commands:
        print(f"\n> {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode())

    ssh.close()

if __name__ == "__main__":
    check()

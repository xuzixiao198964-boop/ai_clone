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
        "ls -la /opt/aiclone/",
        "ls -la /opt/aiclone/*.yml",
        "docker ps"
    ]

    for cmd in commands:
        print(f"\n> {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode())
        error = stderr.read().decode()
        if error:
            print(f"错误: {error}")

    ssh.close()

if __name__ == "__main__":
    check()

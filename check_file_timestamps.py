import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def execute_command(ssh, command):
    stdin, stdout, stderr = ssh.exec_command(command)
    output = stdout.read().decode('utf-8', errors='ignore')
    error = stderr.read().decode('utf-8', errors='ignore')
    return output, error

def main():
    print("Connecting to server...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, PORT, USERNAME, PASSWORD)
        print("Connected\n")

        # Check file on host
        print("=== personality.py on host ===")
        output, _ = execute_command(ssh, "ls -la /opt/aiclone/backend/app/services/personality.py")
        print(output)

        output, _ = execute_command(ssh, "sed -n '69,92p' /opt/aiclone/backend/app/services/personality.py")
        print(output)

        # Check file in container
        print("\n=== personality.py in container ===")
        output, _ = execute_command(ssh, "docker exec backend-app-1 ls -la /app/app/services/personality.py")
        print(output)

        # Check container creation time
        print("\n=== Container info ===")
        output, _ = execute_command(ssh, "docker inspect backend-app-1 --format '{{.Created}}'")
        print(f"Container created: {output}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

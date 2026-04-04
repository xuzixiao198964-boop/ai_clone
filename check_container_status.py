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

        # Check container status
        print("=== Container status ===")
        output, _ = execute_command(ssh, "docker ps -a")
        print(output)

        # Check backend container stats
        print("\n=== Backend container stats ===")
        output, _ = execute_command(ssh, "docker stats --no-stream backend-app-1")
        print(output)

        # Check recent backend logs
        print("\n=== Recent backend logs ===")
        output, _ = execute_command(ssh, "docker logs --tail 10 backend-app-1 2>&1")
        print(output)

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

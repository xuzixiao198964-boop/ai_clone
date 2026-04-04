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

        # Find docker-compose files
        print("=== Finding docker-compose files ===")
        output, _ = execute_command(ssh, "find /opt -name docker-compose.yml 2>/dev/null")
        print(output)

        # Check backend-app container
        print("\n=== Inspect backend-app container ===")
        output, _ = execute_command(ssh, "docker inspect backend-app-1 --format '{{.Config.Image}}'")
        print(f"Image: {output}")

        output, _ = execute_command(ssh, "docker inspect backend-app-1 --format '{{.Mounts}}'")
        print(f"Mounts: {output}")

        # Find where the code is
        print("\n=== Check code location in container ===")
        output, _ = execute_command(ssh, "docker exec backend-app-1 ls -la /app/app/services/")
        print(output)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

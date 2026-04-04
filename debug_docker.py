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

        # Check docker-compose.yml
        print("=== docker-compose.yml ===")
        output, _ = execute_command(ssh, "cat /opt/aiclone/backend/docker-compose.yml")
        print(output)

        # Check all containers (including stopped)
        print("\n=== All containers ===")
        output, _ = execute_command(ssh, "docker ps -a")
        print(output)

        # Check docker networks
        print("\n=== Docker networks ===")
        output, _ = execute_command(ssh, "docker network ls")
        print(output)

        # Try to start with verbose output
        print("\n=== Starting containers (verbose) ===")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker compose up -d 2>&1")
        print(output)
        print(error)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

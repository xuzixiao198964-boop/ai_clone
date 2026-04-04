import paramiko
import time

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

        # Remove the old container
        print("[1] Removing old backend-app-1 container...")
        output, _ = execute_command(ssh, "docker rm -f backend-app-1")
        print(output)

        # Remove other containers
        print("\n[2] Removing other containers...")
        execute_command(ssh, "docker rm -f backend-postgres-1 backend-redis-1 backend-frontend-1")

        # Start all containers
        print("\n[3] Starting all containers...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker compose up -d")
        print(output)

        print("\n[4] Waiting 20 seconds for startup...")
        time.sleep(20)

        # Check status
        print("\n[5] Container status:")
        output, _ = execute_command(ssh, "docker ps")
        print(output)

        # Check backend logs
        print("\n[6] Backend logs (last 30 lines):")
        output, _ = execute_command(ssh, "docker logs --tail 30 backend-app-1 2>&1")
        print(output)

        print("\n\nDone!")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

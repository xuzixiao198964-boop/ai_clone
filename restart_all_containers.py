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

        # Remove all containers
        print("[1] Removing all containers...")
        output, _ = execute_command(ssh, "cd /opt/aiclone/backend && docker compose down")
        print(output)

        # Start all containers
        print("\n[2] Starting all containers...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker compose up -d")
        print(output)

        print("\n[3] Waiting 20 seconds for startup...")
        time.sleep(20)

        # Check status
        print("\n[4] Container status:")
        output, _ = execute_command(ssh, "docker ps")
        print(output)

        # Check backend logs
        print("\n[5] Backend logs (last 20 lines):")
        output, _ = execute_command(ssh, "docker logs --tail 20 backend-app-1")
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

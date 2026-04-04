import paramiko
import time

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("Connecting...")
        ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=15)
        print("Connected\n")

        # Check if backend container is running
        print("=== Container status ===")
        stdin, stdout, stderr = ssh.exec_command("docker ps --filter name=backend-app")
        print(stdout.read().decode('utf-8', errors='ignore'))

        # Get backend logs
        print("\n=== Backend logs (last 100 lines) ===")
        stdin, stdout, stderr = ssh.exec_command("docker logs --tail 100 backend-app-1 2>&1")
        logs = stdout.read().decode('utf-8', errors='ignore')
        print(logs)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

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

        # Start all containers
        print("[1] Starting all containers...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker compose up -d")
        print(output)
        if error:
            print(f"Errors: {error}")

        print("\n[2] Waiting 15 seconds...")
        time.sleep(15)

        # Check status
        print("\n[3] Container status:")
        output, _ = execute_command(ssh, "docker ps")
        print(output)

        # Check backend logs
        print("\n[4] Backend logs (last 30 lines):")
        output, _ = execute_command(ssh, "docker logs --tail 30 backend-app-1")
        print(output)

        print("\n\nDone! Containers should be running now.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

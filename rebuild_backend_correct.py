import paramiko
import time

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def execute_command(ssh, command, timeout=300):
    stdin, stdout, stderr = ssh.exec_command(command, timeout=timeout)
    output = stdout.read().decode('utf-8', errors='ignore')
    error = stderr.read().decode('utf-8', errors='ignore')
    return output, error

def main():
    print("Connecting to server...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=30)
        print("Connected\n")

        # Upload personality.py to host
        print("[1] Uploading personality.py to host...")
        sftp = ssh.open_sftp()
        sftp.put(
            "D:/work/AIClone/backend/app/services/personality.py",
            "/opt/aiclone/backend/app/services/personality.py"
        )
        sftp.close()
        print("Uploaded\n")

        # Stop backend container
        print("[2] Stopping backend container...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker-compose stop app")
        print("Stopped\n")

        # Remove backend container
        print("[3] Removing backend container...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker-compose rm -f app")
        print("Removed\n")

        # Rebuild backend image
        print("[4] Rebuilding backend image (no cache)...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker-compose build --no-cache app", timeout=600)
        print("Build completed\n")

        # Start backend container
        print("[5] Starting backend container...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker-compose up -d app")
        print(output)

        print("\n[6] Waiting for container to start...")
        time.sleep(10)

        # Verify the file in container
        print("\n[7] Verifying personality.py in container...")
        output, _ = execute_command(ssh, "docker exec backend-app-1 cat /app/app/services/personality.py | head -100")
        print(output[:500])

        print("\n\nDone! Backend rebuilt with updated personality.py")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

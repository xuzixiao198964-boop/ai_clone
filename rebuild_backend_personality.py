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

        # Upload personality.py
        print("[1] Uploading personality.py...")
        sftp = ssh.open_sftp()
        sftp.put(
            "D:/work/AIClone/backend/app/services/personality.py",
            "/opt/aiclone/backend/app/services/personality.py"
        )
        sftp.close()
        print("Uploaded\n")

        # Stop and remove backend container
        print("[2] Stopping backend container...")
        execute_command(ssh, "cd /opt/aiclone && docker-compose stop backend")
        execute_command(ssh, "cd /opt/aiclone && docker-compose rm -f backend")
        print("Stopped\n")

        # Rebuild backend image
        print("[3] Rebuilding backend image (this may take a few minutes)...")
        output, error = execute_command(ssh, "cd /opt/aiclone && docker-compose build --no-cache backend", timeout=600)
        print("Build output (last 500 chars):")
        print(output[-500:] if len(output) > 500 else output)

        # Start backend container
        print("\n[4] Starting backend container...")
        output, error = execute_command(ssh, "cd /opt/aiclone && docker-compose up -d backend")
        print(output)

        print("\n[5] Waiting for container to start...")
        time.sleep(10)

        # Check container status
        output, _ = execute_command(ssh, "docker ps --filter name=backend")
        print(output)

        print("\nDone! Backend rebuilt and restarted.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

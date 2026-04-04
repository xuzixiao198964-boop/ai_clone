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

        # Stop frontend
        print("[1] Stopping frontend container...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker compose stop frontend")
        print("Stopped")

        # Remove frontend container and image
        print("\n[2] Removing frontend container and image...")
        execute_command(ssh, "docker rm backend-frontend-1")
        execute_command(ssh, "docker rmi backend-frontend")
        print("Removed")

        # Rebuild with --no-cache
        print("\n[3] Rebuilding frontend with --no-cache...")
        print("This will take 2-3 minutes...")
        output, _ = execute_command(ssh, "cd /opt/aiclone/backend && docker compose build --no-cache frontend")
        print("Build command sent")

        # Wait for build
        print("\n[4] Waiting 120 seconds for build to complete...")
        time.sleep(120)

        # Start frontend
        print("\n[5] Starting frontend...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker compose up -d frontend")

        print("\n[6] Waiting 10 seconds...")
        time.sleep(10)

        # Check status
        print("\n[7] Container status:")
        output, _ = execute_command(ssh, "docker ps --filter name=frontend")
        print(output)

        # Check build time
        print("\n[8] Checking assets timestamp:")
        output, _ = execute_command(ssh, "docker exec backend-frontend-1 ls -lh /usr/share/nginx/html/assets/ | head -5")
        print(output)

        print("\n\nDone! Frontend rebuilt from scratch.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

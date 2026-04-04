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

        # Stop all containers
        print("[1] Stopping all containers...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker-compose down")
        print("Stopped\n")

        # Remove backend image
        print("[2] Removing backend-app image...")
        output, _ = execute_command(ssh, "docker rmi backend-app -f")
        print(output)

        # Rebuild with no cache
        print("[3] Rebuilding backend image (this will take a few minutes)...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker-compose build --no-cache app", timeout=600)
        if error:
            print(f"Build errors: {error[:500]}")
        print("Build completed\n")

        # Start all containers
        print("[4] Starting all containers...")
        output, error = execute_command(ssh, "cd /opt/aiclone/backend && docker-compose up -d")
        print(output)

        print("\n[5] Waiting for containers to start...")
        time.sleep(15)

        # Verify file in container
        print("\n[6] Verifying personality.py in new container...")
        output, _ = execute_command(ssh, "docker exec backend-app-1 ls -la /app/app/services/personality.py")
        print(output)

        output, _ = execute_command(ssh, "docker exec backend-app-1 sed -n '69,92p' /app/app/services/personality.py")
        print(output)

        print("\n\nDone! Please test the API now.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

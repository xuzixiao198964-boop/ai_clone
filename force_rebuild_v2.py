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

        # Check which docker compose command works
        print("[0] Checking docker compose command...")
        output1, _ = execute_command(ssh, "which docker-compose")
        output2, _ = execute_command(ssh, "docker compose version")
        print(f"docker-compose path: {output1}")
        print(f"docker compose version: {output2}")

        # Use docker compose (without hyphen)
        compose_cmd = "docker compose"

        # Stop all containers
        print("\n[1] Stopping all containers...")
        output, _ = execute_command(ssh, f"cd /opt/aiclone/backend && {compose_cmd} down")
        print(output)

        # Remove backend image
        print("\n[2] Removing backend-app image...")
        output, _ = execute_command(ssh, "docker rmi backend-app -f")
        print(output)

        # Rebuild with no cache
        print("\n[3] Rebuilding backend image...")
        output, error = execute_command(ssh, f"cd /opt/aiclone/backend && {compose_cmd} build --no-cache app", timeout=600)
        print("Build output (last 1000 chars):")
        print(output[-1000:] if len(output) > 1000 else output)

        # Start all containers
        print("\n[4] Starting all containers...")
        output, error = execute_command(ssh, f"cd /opt/aiclone/backend && {compose_cmd} up -d")
        print(output)

        print("\n[5] Waiting for containers to start...")
        time.sleep(15)

        # Verify file in container
        print("\n[6] Verifying personality.py in new container...")
        output, _ = execute_command(ssh, "docker exec backend-app-1 ls -la /app/app/services/personality.py")
        print(output)

        output, _ = execute_command(ssh, "docker exec backend-app-1 sed -n '76,91p' /app/app/services/personality.py")
        print("\nget_profile method (lines 76-91):")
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

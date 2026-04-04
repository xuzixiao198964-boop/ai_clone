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

        # Upload MBTITest.tsx
        print("[1] Uploading MBTITest.tsx...")
        sftp = ssh.open_sftp()
        sftp.put(
            r"D:\work\AIClone\frontend\src\pages\Onboarding\MBTITest.tsx",
            "/opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx"
        )
        sftp.close()
        print("Uploaded")

        # Rebuild frontend
        print("\n[2] Rebuilding frontend container...")
        output, _ = execute_command(ssh, "cd /opt/aiclone/backend && docker compose build frontend")
        print("Build started")

        # Wait for build
        print("\n[3] Waiting 60 seconds for build...")
        time.sleep(60)

        # Restart frontend
        print("\n[4] Restarting frontend...")
        execute_command(ssh, "cd /opt/aiclone/backend && docker compose restart frontend")

        print("\n[5] Waiting 10 seconds...")
        time.sleep(10)

        # Check status
        print("\n[6] Container status:")
        output, _ = execute_command(ssh, "docker ps --filter name=frontend")
        print(output)

        print("\n\nDone! Frontend updated.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

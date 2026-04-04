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

        # Upload personality.py
        print("[1] Uploading personality.py...")
        sftp = ssh.open_sftp()
        sftp.put(
            "D:/work/AIClone/backend/app/services/personality.py",
            "/opt/aiclone/backend/app/services/personality.py"
        )
        sftp.close()
        print("Uploaded\n")

        # Restart backend container
        print("[2] Restarting backend container...")
        output, error = execute_command(ssh, "cd /opt/aiclone && docker-compose restart backend")
        print(output)

        print("\n[3] Waiting for container to start...")
        time.sleep(5)

        # Check container status
        output, _ = execute_command(ssh, "docker ps --filter name=backend")
        print(output)

        print("\nDone!")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

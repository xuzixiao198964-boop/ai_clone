import paramiko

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

        # Copy the updated file directly into the running container
        print("[1] Copying updated personality.py into container...")
        output, error = execute_command(ssh,
            "docker cp /opt/aiclone/backend/app/services/personality.py backend-app-1:/app/app/services/personality.py")
        print(f"Copy result: {output if output else 'Success'}")

        # Restart the container to reload the code
        print("\n[2] Restarting container...")
        output, _ = execute_command(ssh, "docker restart backend-app-1")
        print(output)

        import time
        print("\n[3] Waiting 10 seconds for container to start...")
        time.sleep(10)

        # Verify the file
        print("\n[4] Verifying file in container...")
        output, _ = execute_command(ssh, "docker exec backend-app-1 ls -la /app/app/services/personality.py")
        print(output)

        output, _ = execute_command(ssh, "docker exec backend-app-1 sed -n '76,91p' /app/app/services/personality.py")
        print("\nget_profile method:")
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

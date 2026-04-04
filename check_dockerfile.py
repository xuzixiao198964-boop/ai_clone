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

        # Check Dockerfile
        print("=== Dockerfile ===")
        output, _ = execute_command(ssh, "cat /opt/aiclone/backend/Dockerfile")
        print(output)

        # Check directory structure
        print("\n=== Directory structure ===")
        output, _ = execute_command(ssh, "ls -la /opt/aiclone/backend/")
        print(output)

        # Check if there's another copy of the code
        print("\n=== Find all personality.py files ===")
        output, _ = execute_command(ssh, "find /opt/aiclone -name personality.py -type f 2>/dev/null")
        print(output)

        # Check each file
        for line in output.strip().split('\n'):
            if line:
                print(f"\n=== {line} ===")
                out, _ = execute_command(ssh, f"ls -la {line}")
                print(out)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

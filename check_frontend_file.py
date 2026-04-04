import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("Connecting...")
        ssh.connect(HOST, PORT, USERNAME, PASSWORD, timeout=15)
        print("Connected\n")

        # Check if the file exists in the host
        print("=== Checking host file ===")
        stdin, stdout, stderr = ssh.exec_command("ls -lh /opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx")
        print(stdout.read().decode('utf-8', errors='ignore'))

        # Check the filter line in the file
        print("\n=== Checking for filter in host file ===")
        stdin, stdout, stderr = ssh.exec_command("grep -n 'filter(msg => msg' /opt/aiclone/frontend/src/pages/Onboarding/MBTITest.tsx")
        result = stdout.read().decode('utf-8', errors='ignore')
        if result:
            print("Found filter:", result)
        else:
            print("Filter NOT found in host file!")

        # Check frontend container
        print("\n=== Checking frontend container ===")
        stdin, stdout, stderr = ssh.exec_command("docker exec backend-frontend-1 ls -lh /usr/share/nginx/html/assets/ | head -5")
        print(stdout.read().decode('utf-8', errors='ignore'))

        # Check when frontend image was built
        print("\n=== Frontend image info ===")
        stdin, stdout, stderr = ssh.exec_command("docker images | grep frontend")
        print(stdout.read().decode('utf-8', errors='ignore'))

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

import paramiko
import time

# 服务器配置
HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def execute_command(ssh, command):
    """执行命令并返回输出"""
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
        print("Connected successfully\n")

        # 检查personality.py文件
        print("=== 检查personality.py文件 ===")
        output, _ = execute_command(ssh, "cat /opt/aiclone/backend/app/routers/personality.py")
        print(output[:500])

        # 检查__init__.py中的路由注册
        print("\n=== 检查路由注册 ===")
        output, _ = execute_command(ssh, "cat /opt/aiclone/backend/app/routers/__init__.py")
        print(output)

        # 检查容器日志
        print("\n=== 检查后端容器日志（最后50行）===")
        output, _ = execute_command(ssh, "docker logs --tail 50 backend")
        print(output)

        # 测试API
        print("\n=== 测试personality API ===")
        output, _ = execute_command(ssh, """
curl -X GET http://localhost:8000/api/v1/personality/profile \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0X3VzZXJfNDE0NCIsImV4cCI6MTc0MjU1NTU5Mn0.xyz" \
  -v
""")
        print(output)

    except Exception as e:
        print(f"错误: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新构建并部署后端容器
"""
import paramiko
import sys
import time

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "HgzZUEe7HUh8"
SERVER_PATH = "/opt/aiclone"

def run_ssh_command(ssh, command, print_output=True):
    """执行SSH命令并返回结果"""
    stdin, stdout, stderr = ssh.exec_command(command)
    out = stdout.read().decode('utf-8')
    err = stderr.read().decode('utf-8')
    if print_output:
        if out:
            print(out)
        if err and 'warning' not in err.lower():
            print(f"stderr: {err}")
    return out, err

def main():
    print("=" * 60)
    print("重新构建后端容器")
    print("=" * 60)

    # 连接服务器
    print("\n[1] 连接服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, PORT, USERNAME, PASSWORD)
        print("✓ SSH连接成功")
    except Exception as e:
        print(f"❌ SSH连接失败: {e}")
        return False

    # 停止并删除旧容器
    print("\n[2] 停止并删除旧容器...")
    run_ssh_command(ssh, "docker stop backend-app-1")
    run_ssh_command(ssh, "docker rm backend-app-1")
    print("✓ 旧容器已删除")

    # 重新构建镜像
    print("\n[3] 重新构建镜像（这可能需要几分钟）...")
    out, err = run_ssh_command(ssh, f"cd {SERVER_PATH}/backend && docker build --no-cache -t backend-app .")
    if "Successfully built" in out or "Successfully tagged" in out:
        print("✓ 镜像构建成功")
    else:
        print("⚠ 构建可能有问题，请检查输出")

    # 启动新容器
    print("\n[4] 启动新容器...")
    start_cmd = """docker run -d \
  --name backend-app-1 \
  --network backend_aiclone-net \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://aiclone:aiclone123@postgres:5432/aiclone \
  -e REDIS_URL=redis://redis:6379/0 \
  -e SECRET_KEY=your-secret-key-here-change-in-production \
  backend-app"""

    out, err = run_ssh_command(ssh, start_cmd)
    if len(out.strip()) == 64:  # Docker container ID
        print(f"✓ 容器启动成功: {out.strip()[:12]}")
    else:
        print("⚠ 容器启动可能有问题")

    # 等待容器启动
    print("\n[5] 等待容器启动...")
    time.sleep(5)

    # 检查容器状态
    out, err = run_ssh_command(ssh, "docker ps | grep backend-app")
    if "backend-app" in out:
        print("✓ 容器运行正常")
    else:
        print("❌ 容器未运行")
        run_ssh_command(ssh, "docker logs backend-app-1")

    # 验证文件
    print("\n[6] 验证容器内文件...")
    out, err = run_ssh_command(ssh,
        "docker exec backend-app-1 ls /app/app/routers/user_model.py",
        print_output=False)
    if "user_model.py" in out:
        print("✓ user_model.py 存在")
    else:
        print("❌ user_model.py 不存在")

    # 测试API
    print("\n[7] 测试API...")
    time.sleep(3)
    out, err = run_ssh_command(ssh,
        "curl -s http://localhost:8000/openapi.json | grep user-model",
        print_output=False)
    if "user-model" in out:
        print("✓ user-model API已注册")
    else:
        print("❌ user-model API未找到")

    ssh.close()

    print("\n" + "=" * 60)
    print("重新构建完成！")
    print("=" * 60)
    print("\n测试命令:")
    print("curl http://67.209.191.197:8000/api/v1/user-model/complete")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()

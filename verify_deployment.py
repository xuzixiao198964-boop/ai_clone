#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证部署状态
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

def run_ssh_command(ssh, command):
    """执行SSH命令并返回结果"""
    stdin, stdout, stderr = ssh.exec_command(command)
    return stdout.read().decode('utf-8'), stderr.read().decode('utf-8')

def main():
    print("=" * 60)
    print("验证部署状态")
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

    # 检查文件是否存在
    print("\n[2] 检查服务器文件...")
    files_to_check = [
        "/opt/aiclone/backend/app/services/user_model.py",
        "/opt/aiclone/backend/app/routers/user_model.py",
        "/opt/aiclone/backend/app/routers/__init__.py",
    ]

    for file in files_to_check:
        out, err = run_ssh_command(ssh, f"ls -lh {file}")
        if "No such file" in out or "No such file" in err:
            print(f"  ❌ {file} - 不存在")
        else:
            print(f"  ✓ {file}")

    # 检查容器状态
    print("\n[3] 检查容器状态...")
    out, err = run_ssh_command(ssh, "docker ps | grep backend-app")
    if "backend-app" in out:
        print("  ✓ backend-app容器运行中")
        print(out.strip())
    else:
        print("  ❌ backend-app容器未运行")

    # 检查容器内的文件
    print("\n[4] 检查容器内的文件...")
    out, err = run_ssh_command(ssh, "docker exec backend-app-1 ls -lh /app/app/routers/user_model.py")
    if "No such file" in out or "No such file" in err:
        print("  ❌ 容器内文件不存在")
        print(f"  错误: {err}")
    else:
        print("  ✓ 容器内文件存在")

    # 测试Python导入
    print("\n[5] 测试Python模块导入...")
    out, err = run_ssh_command(ssh,
        'docker exec backend-app-1 python -c "from app.routers.user_model import router; print(\'OK\')"')
    if "OK" in out:
        print("  ✓ 模块导入成功")
    else:
        print("  ❌ 模块导入失败")
        print(f"  错误: {err}")

    # 检查路由注册
    print("\n[6] 检查路由注册...")
    out, err = run_ssh_command(ssh,
        'docker exec backend-app-1 python -c "from app.routers import all_routers; print(len(all_routers))"')
    if out.strip().isdigit():
        print(f"  ✓ 注册了 {out.strip()} 个路由")
    else:
        print("  ❌ 无法获取路由数量")

    # 检查日志
    print("\n[7] 检查后端日志...")
    out, err = run_ssh_command(ssh, "docker logs --tail=20 backend-app-1 2>&1")
    if "Application startup complete" in out:
        print("  ✓ 应用启动成功")
    if "error" in out.lower() or "exception" in out.lower():
        print("  ⚠ 发现错误信息:")
        for line in out.split('\n'):
            if 'error' in line.lower() or 'exception' in line.lower():
                print(f"    {line}")

    ssh.close()

    print("\n" + "=" * 60)
    print("验证完成")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()

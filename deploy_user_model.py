#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
部署用户模型功能到服务器
"""
import paramiko
import os
import sys
import tarfile
import shutil
from pathlib import Path

# 设置输出编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 服务器配置
HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "HgzZUEe7HUh8"
SERVER_PATH = "/opt/aiclone"

def main():
    print("=" * 60)
    print("部署用户模型功能")
    print("=" * 60)

    # 1. 打包文件
    print("\n[1/4] 打包更新文件...")
    package_file = "user_model_update.tar.gz"

    files_to_package = [
        "backend/app/services/user_model.py",
        "backend/app/services/mbti.py",
        "backend/app/routers/user_model.py",
        "backend/app/routers/__init__.py"
    ]

    # 检查文件是否存在
    for file in files_to_package:
        if not os.path.exists(file):
            print(f"❌ 文件不存在: {file}")
            return False

    # 打包
    try:
        with tarfile.open(package_file, "w:gz") as tar:
            for file in files_to_package:
                tar.add(file)
                print(f"  ✓ {file}")
        print(f"✓ 打包完成: {package_file}")
    except Exception as e:
        print(f"❌ 打包失败: {e}")
        return False

    # 2. 连接服务器
    print("\n[2/4] 连接服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(HOST, PORT, USERNAME, PASSWORD)
        print("✓ SSH连接成功")
    except Exception as e:
        print(f"❌ SSH连接失败: {e}")
        return False

    # 3. 上传文件
    print("\n[3/4] 上传文件...")
    try:
        sftp = ssh.open_sftp()
        sftp.put(package_file, f"{SERVER_PATH}/{package_file}")
        sftp.close()
        print("✓ 文件上传成功")
    except Exception as e:
        print(f"❌ 文件上传失败: {e}")
        ssh.close()
        return False

    # 4. 解压并重启服务
    print("\n[4/4] 解压并重启服务...")
    full_command = f"""
cd {SERVER_PATH} && \
tar -xzf {package_file} && \
rm {package_file} && \
docker restart backend-app-1 && \
sleep 3 && \
docker ps | grep backend-app
"""

    try:
        print(f"  执行命令...")
        stdin, stdout, stderr = ssh.exec_command(full_command)
        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')

        if output:
            print(output)
        if error and 'warning' not in error.lower():
            print(f"  stderr: {error}")

        exit_status = stdout.channel.recv_exit_status()
        if exit_status == 0:
            print("✓ 服务重启成功")
        else:
            print(f"❌ 命令执行失败，退出码: {exit_status}")
            ssh.close()
            return False
    except Exception as e:
        print(f"❌ 服务重启失败: {e}")
        ssh.close()
        return False

    # 关闭连接
    ssh.close()

    # 清理本地打包文件
    if os.path.exists(package_file):
        os.remove(package_file)

    print("\n" + "=" * 60)
    print("部署完成！")
    print("=" * 60)
    print("\n下一步:")
    print("1. 访问 http://67.209.191.197 测试前端")
    print("2. 完成MBTI测试，检查是否自动生成用户模型")
    print("3. 测试用户模型API: GET /api/v1/user-model/me")

    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查后端日志"""

import paramiko

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "HgzZUEe7HUh8"

def check_logs():
    """检查后端容器日志"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print("连接服务器...")
        ssh.connect(HOST, PORT, USERNAME, PASSWORD)

        print("\n查看最近50行日志:")
        print("=" * 60)
        stdin, stdout, stderr = ssh.exec_command("docker logs backend-app-1 --tail 50")

        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')

        if output:
            print(output)
        if error:
            print("STDERR:", error)

    except Exception as e:
        print(f"错误: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_logs()

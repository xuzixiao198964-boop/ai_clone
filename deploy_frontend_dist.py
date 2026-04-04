import paramiko
import tarfile
import os

HOST = "67.209.191.197"
PORT = 22
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

def deploy():
    # 打包dist目录
    print("打包前端构建文件...")
    tar_path = r"D:\work\AIClone\frontend_dist.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tar:
        tar.add(r"D:\work\AIClone\frontend\dist", arcname="dist")
    print(f"已创建 {tar_path}")

    # 上传
    print("\n连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, PORT, USERNAME, PASSWORD)

    print("上传文件...")
    sftp = ssh.open_sftp()
    sftp.put(tar_path, "/tmp/frontend_dist.tar.gz")
    sftp.close()
    print("已上传到 /tmp/frontend_dist.tar.gz")

    # 解压并复制到容器
    commands = [
        "cd /tmp && tar -xzf frontend_dist.tar.gz",
        "docker cp /tmp/dist/. backend-frontend-1:/usr/share/nginx/html/",
        "docker restart backend-frontend-1",
        "sleep 10",
        "docker ps | grep frontend",
        "rm -rf /tmp/dist /tmp/frontend_dist.tar.gz"
    ]

    print("\n执行部署命令...")
    for cmd in commands:
        print(f"\n> {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode()
        error = stderr.read().decode()
        if output:
            print(output)
        if error and "WARNING" not in error:
            print(f"错误: {error}")

    ssh.close()

    # 清理本地文件
    os.remove(tar_path)
    print("\n部署完成！")

if __name__ == "__main__":
    deploy()

"""
数据库迁移脚本：为User表添加metadata字段
"""
import paramiko
import sys

SERVER = "67.209.191.197"
USERNAME = "root"
PASSWORD = "2Rau8P29ZWvH"

MIGRATION_SQL = """
-- 为users表添加metadata字段
ALTER TABLE users ADD COLUMN IF NOT EXISTS metadata JSONB;

-- 为现有用户初始化metadata为空对象
UPDATE users SET metadata = '{}' WHERE metadata IS NULL;
"""

def run_migration():
    print("连接到服务器...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(SERVER, username=USERNAME, password=PASSWORD)
        print("已连接到服务器")

        # 执行迁移SQL
        print("\n执行数据库迁移...")
        cmd = f"""docker exec backend-postgres-1 psql -U aiclone -d aiclone -c "{MIGRATION_SQL.replace('"', '\\"')}" """
        stdin, stdout, stderr = ssh.exec_command(cmd)

        output = stdout.read().decode('utf-8', errors='ignore')
        error = stderr.read().decode('utf-8', errors='ignore')

        if output:
            print("输出:", output)
        if error and 'ALTER TABLE' not in error:
            print("错误:", error)
            return False

        print("数据库迁移完成")
        return True

    except Exception as e:
        print(f"迁移失败: {e}")
        return False
    finally:
        ssh.close()

if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)

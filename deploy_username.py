import paramiko, tarfile, os, time, io

HOST = "67.209.191.197"
USER = "root"
PASS = "HgzZUEe7HUh8"
LOCAL = r"D:\work\AIClone"
REMOTE = "/opt/aiclone"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=22, username=USER, password=PASS)
sftp = ssh.open_sftp()

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    for root, dirs, files in os.walk(os.path.join(LOCAL, "backend", "app")):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, LOCAL).replace("\\", "/")
            tar.add(full, arcname=arc)
    for root, dirs, files in os.walk(os.path.join(LOCAL, "backend", "tests")):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, LOCAL).replace("\\", "/")
            tar.add(full, arcname=arc)
    for root, dirs, files in os.walk(os.path.join(LOCAL, "frontend", "src")):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, LOCAL).replace("\\", "/")
            tar.add(full, arcname=arc)

buf.seek(0)
with sftp.file(f"{REMOTE}/project.tar.gz", "wb") as f:
    f.write(buf.read())
print("Uploaded")

def run(cmd):
    print(f"\n>>> {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=600)
    out = stdout.read().decode()
    err = stderr.read().decode()
    if out.strip():
        print(out.strip())
    if err.strip():
        for line in err.strip().split("\n"):
            if "warning" in line.lower():
                continue
            print(line)
    return out

run(f"cd {REMOTE} && tar xzf project.tar.gz")

# Need to drop old DB since schema changed (phone column → username column)
run(f"cd {REMOTE}/backend && docker compose exec -T postgres psql -U aiclone -d aiclone -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;' 2>&1")

# Rebuild both backend and frontend
run(f"cd {REMOTE}/backend && docker compose build --no-cache app frontend 2>&1 | tail -10")

# Restart everything
run(f"cd {REMOTE}/backend && docker compose down 2>&1")
run(f"cd {REMOTE}/backend && docker compose up -d 2>&1")

print("\nWaiting for startup...")
time.sleep(15)

run('docker ps --format "table {{.Names}}\\t{{.Status}}"')
run("curl -s http://localhost/health")

print("\n" + "=" * 70)
print("BACKEND TESTS")
print("=" * 70)
run(f"cd {REMOTE}/backend && docker compose exec -T app python -m pytest --tb=short -q 2>&1 | tail -10")

print("\n" + "=" * 70)
print("FRONTEND TESTS")
print("=" * 70)
run(f'cd {REMOTE}/frontend && docker run --rm -v {REMOTE}/frontend:/work -w /work node:20-alpine sh -c "npm install --legacy-peer-deps 2>/dev/null && npx vitest run --coverage 2>&1" 2>&1 | tail -15')

print("\n=== Test admin login ===")
run('curl -s http://localhost/api/v1/auth/login -H "Content-Type: application/json" -d \'{"username":"wsxzx","password":"Xuzi-xiao198964"}\'')

print("\n=== Done ===")
ssh.close()

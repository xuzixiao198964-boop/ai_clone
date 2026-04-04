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
    base = LOCAL
    for rel in [
        "frontend/src/pages/AdminLogin/AdminLogin.tsx",
        "frontend/src/pages/AdminLogin/AdminLogin.test.tsx",
        "frontend/src/components/ProtectedRoute/ProtectedRoute.tsx",
        "frontend/src/components/ProtectedRoute/ProtectedRoute.test.tsx",
        "frontend/src/App.tsx",
        "frontend/src/App.css",
    ]:
        full = os.path.join(base, rel)
        tar.add(full, arcname=rel)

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
run(f"mkdir -p {REMOTE}/frontend/src/pages/AdminLogin")
run(f"cd {REMOTE} && tar xzf project.tar.gz")

run(f"cd {REMOTE}/backend && docker compose build --no-cache frontend 2>&1 | tail -5")
run(f"cd {REMOTE}/backend && docker compose up -d 2>&1")

print("\nWaiting for startup...")
time.sleep(10)

run('docker ps --format "table {{.Names}}\\t{{.Status}}"')
run("curl -s http://localhost/health")

print("\n" + "=" * 70)
print("FRONTEND TESTS")
print("=" * 70)
run(f'cd {REMOTE}/frontend && docker run --rm -v {REMOTE}/frontend:/work -w /work node:20-alpine sh -c "npm install --legacy-peer-deps 2>/dev/null && npx vitest run --coverage 2>&1" 2>&1 | tail -40')

print("\n=== Verify admin login page ===")
run("curl -s -o /dev/null -w '%{http_code}' http://localhost/admin/login")

print("\n=== Done ===")
ssh.close()

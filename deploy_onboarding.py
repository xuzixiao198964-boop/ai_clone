import paramiko, tarfile, os, time, io

HOST = "67.209.191.197"
LOCAL = r"D:\work\AIClone"
REMOTE = "/opt/aiclone"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=22, username="root", password="HgzZUEe7HUh8")
sftp = ssh.open_sftp()

files_to_upload = [
    # Backend changes
    "backend/app/models.py",
    "backend/app/schemas.py",
    "backend/app/routers/users.py",
    "backend/app/services/user.py",
    "backend/tests/test_users.py",
    # Frontend changes
    "frontend/src/types/index.ts",
    "frontend/src/api/user.ts",
    "frontend/src/api/user.test.ts",
    "frontend/src/api/emotion.ts",
    "frontend/src/api/emotion.test.ts",
    "frontend/src/store/auth.ts",
    "frontend/src/store/auth.test.tsx",
    "frontend/src/App.tsx",
    "frontend/src/App.test.tsx",
    "frontend/src/App.css",
    "frontend/src/pages/Login/Login.tsx",
    "frontend/src/pages/Login/Login.test.tsx",
    "frontend/src/pages/Register/Register.tsx",
    "frontend/src/pages/Register/Register.test.tsx",
    "frontend/src/pages/Onboarding/Onboarding.tsx",
    "frontend/src/pages/Onboarding/Onboarding.test.tsx",
    "frontend/src/components/ProtectedRoute/ProtectedRoute.tsx",
    "frontend/src/components/ProtectedRoute/ProtectedRoute.test.tsx",
    "frontend/src/components/Layout/Layout.test.tsx",
    "frontend/src/components/AdminLayout/AdminLayout.test.tsx",
    "frontend/src/pages/AdminDashboard/Dashboard.test.tsx",
    "frontend/src/pages/AdminDashboard/Users.test.tsx",
    "frontend/src/pages/AdminLogin/AdminLogin.test.tsx",
    "frontend/src/pages/Profile/Profile.test.tsx",
    "frontend/src/__tests__/integration.test.tsx",
]

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    for rel in files_to_upload:
        full = os.path.join(LOCAL, rel)
        if os.path.exists(full):
            tar.add(full, arcname=rel)
        else:
            print(f"WARN: {rel} not found, skipping")
buf.seek(0)
with sftp.file(f"{REMOTE}/project.tar.gz", "wb") as f:
    f.write(buf.read())
print(f"Uploaded {len(files_to_upload)} files")


def run(cmd):
    print(f"\n>>> {cmd}")
    si, so, se = ssh.exec_command(cmd, timeout=600)
    out = so.read().decode().strip()
    err = se.read().decode().strip()
    if out:
        print(out)
    if err:
        for line in err.split("\n")[-5:]:
            print("STDERR:", line)


run(f"cd {REMOTE} && tar xzf project.tar.gz")

# Drop and recreate DB tables (new column added to users)
run(f"cd {REMOTE}/backend && docker compose exec -T app python -c \"import asyncio; from app.database import engine, Base; asyncio.run(engine.dispose())\" 2>&1 || true")
run(f"cd {REMOTE}/backend && docker compose down 2>&1 | tail -3")
run(f"cd {REMOTE}/backend && docker compose build --no-cache app frontend 2>&1 | tail -5")
run(f"cd {REMOTE}/backend && docker compose up -d 2>&1")
time.sleep(15)
run("curl -s http://localhost/health")

# Run backend tests
test_be = (
    'cd /opt/aiclone/backend && docker compose exec -T app python -m pytest --tb=short -q 2>&1 | tail -5'
)
run(test_be)

# Run frontend tests
test_fe = (
    'cd /opt/aiclone/frontend && docker run --rm -v /opt/aiclone/frontend:/work -w /work node:20-alpine '
    'sh -c "npm install --legacy-peer-deps 2>/dev/null && npx vitest run --coverage 2>&1" 2>&1 | tail -15'
)
run(test_fe)

print("\nDone")
ssh.close()

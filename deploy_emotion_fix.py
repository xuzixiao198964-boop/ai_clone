import paramiko, tarfile, os, time, io

HOST = "67.209.191.197"
LOCAL = r"D:\work\AIClone"
REMOTE = "/opt/aiclone"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=22, username="root", password="HgzZUEe7HUh8")
sftp = ssh.open_sftp()

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    for rel in [
        "frontend/src/api/emotion.ts",
        "frontend/src/api/emotion.test.ts",
    ]:
        tar.add(os.path.join(LOCAL, rel), arcname=rel)
buf.seek(0)
with sftp.file(f"{REMOTE}/project.tar.gz", "wb") as f:
    f.write(buf.read())
print("Uploaded")

def run(cmd):
    print(f"\n>>> {cmd}")
    si, so, se = ssh.exec_command(cmd, timeout=600)
    out = so.read().decode().strip()
    err = se.read().decode().strip()
    if out:
        print(out)
    if err:
        print("STDERR:", err)

run(f"cd {REMOTE} && tar xzf project.tar.gz")
run(f"cd {REMOTE}/backend && docker compose build --no-cache frontend 2>&1 | tail -5")
run(f"cd {REMOTE}/backend && docker compose up -d 2>&1")
time.sleep(10)
run("curl -s http://localhost/health")

test_cmd = 'cd /opt/aiclone/frontend && docker run --rm -v /opt/aiclone/frontend:/work -w /work node:20-alpine sh -c "npm install --legacy-peer-deps 2>/dev/null && npx vitest run --coverage 2>&1" 2>&1 | tail -20'
run(test_cmd)

print("\nDone")
ssh.close()

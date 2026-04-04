import paramiko, tarfile, os, time

base = r'D:\work\AIClone'
tar_path = os.path.join(base, 'project.tar.gz')
skip = {'__pycache__', '.pytest_cache', '.coverage', 'node_modules', '.vite', 'dist'}

print("=== Packaging ===")
with tarfile.open(tar_path, 'w:gz') as tar:
    for subdir in ['backend', 'frontend']:
        src = os.path.join(base, subdir)
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in skip]
            for f in files:
                if f.endswith('.pyc'):
                    continue
                full = os.path.join(root, f)
                arcname = os.path.relpath(full, base)
                tar.add(full, arcname=arcname)
print("Packaged")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

sftp = client.open_sftp()
sftp.put(tar_path, '/opt/aiclone/project.tar.gz')
sftp.close()
print("Uploaded")

def run(cmd, timeout=300):
    print(f">>> {cmd[:100]}")
    _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode()
    err = stderr.read().decode()
    text = (out + err).encode('ascii', errors='replace').decode('ascii')
    if text.strip():
        print(text[-2000:] if len(text) > 2000 else text)
    return out, err

run('cd /opt/aiclone && tar xzf project.tar.gz')
run('cd /opt/aiclone/backend && docker compose down --remove-orphans 2>&1')
run('cd /opt/aiclone/backend && docker compose build --no-cache 2>&1 | tail -10')
run('cd /opt/aiclone/backend && docker compose up -d 2>&1')

print("\n=== Waiting for services ===")
time.sleep(10)

run('docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"')
run('curl -s http://localhost:8000/health')

print("\n=== Admin Login Test ===")
run('curl -s http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d \'{"phone":"admin","password":"admin123"}\'')

print("\n=== Backend Tests ===")
run('cd /opt/aiclone/backend && docker compose exec -T app pip install pytest pytest-asyncio pytest-cov httpx aiosqlite -q 2>&1 | tail -3')
out, _ = run('cd /opt/aiclone/backend && docker compose exec -T app python -m pytest tests/ -v --tb=short --cov=app --cov-report=term-missing 2>&1 | tail -60', timeout=300)

print("\n=== Frontend Tests ===")
out, err = run(
    'cd /opt/aiclone/frontend && docker run --rm -v /opt/aiclone/frontend:/work -w /work '
    'node:20-alpine sh -c "npm install --prefer-offline 2>&1 | tail -3 && npx vitest run 2>&1" '
    '| tail -30',
    timeout=600,
)

client.close()
print("\n=== Done ===")

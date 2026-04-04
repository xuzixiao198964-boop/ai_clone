import paramiko, tarfile, os, time

base = r'D:\work\AIClone'
tar_path = os.path.join(base, 'project.tar.gz')
skip = {'__pycache__', '.pytest_cache', '.coverage', 'node_modules', '.vite', 'dist'}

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

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

sftp = client.open_sftp()
sftp.put(tar_path, '/opt/aiclone/project.tar.gz')
sftp.close()
print('Uploaded')

def run(cmd, timeout=300):
    print(f">>> {cmd[:100]}")
    _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode()
    err = stderr.read().decode()
    text = (out + err).encode('ascii', errors='replace').decode('ascii')
    if text.strip():
        print(text[-3000:] if len(text) > 3000 else text)
    return out, err

run('cd /opt/aiclone && tar xzf project.tar.gz')
run('cd /opt/aiclone/backend && docker compose down 2>&1')
run('cd /opt/aiclone/backend && docker compose build --no-cache app 2>&1 | tail -5')
run('cd /opt/aiclone/backend && docker compose build --no-cache frontend 2>&1 | tail -5')
run('cd /opt/aiclone/backend && docker compose up -d 2>&1')

print("\nWaiting for startup...")
time.sleep(10)

print("\n=== Backend Tests ===")
run('cd /opt/aiclone/backend && docker compose exec -T app pip install pytest pytest-asyncio pytest-cov httpx aiosqlite -q 2>&1 | tail -3')
run('cd /opt/aiclone/backend && docker compose exec -T app python -m pytest tests/ -v --tb=short --cov=app --cov-report=term-missing 2>&1 | tail -60', timeout=300)

print("\n=== Frontend Tests ===")
run(
    'cd /opt/aiclone/frontend && docker run --rm -v /opt/aiclone/frontend:/work -w /work '
    'node:20-alpine sh -c "npm install --prefer-offline 2>&1 | tail -3 && npx vitest run 2>&1" '
    '| tail -20',
    timeout=600,
)

print("\n=== Verify Admin ===")
run('curl -s http://localhost:8000/health')
run('curl -s http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d \'{"phone":"admin","password":"admin123"}\'')

client.close()
print("\nDone")

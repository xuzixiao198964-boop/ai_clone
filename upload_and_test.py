import paramiko, tarfile, os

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

cmds = [
    'cd /opt/aiclone && tar xzf project.tar.gz',
    'cd /opt/aiclone/backend && docker compose build --no-cache frontend 2>&1 | tail -5',
    'cd /opt/aiclone/backend && docker compose up -d 2>&1',
]
for cmd in cmds:
    print(f'>>> {cmd[:80]}')
    _, stdout, stderr = client.exec_command(cmd, timeout=300)
    out = stdout.read().decode()
    err = stderr.read().decode()
    if out.strip():
        print(out[-500:])
    if err.strip():
        print(err[-500:])
    print()

# Run frontend tests
print("=" * 60)
print("FRONTEND TESTS")
print("=" * 60)
cmd = (
    'cd /opt/aiclone/frontend && '
    'docker run --rm -v /opt/aiclone/frontend:/work -w /work '
    'node:20-alpine sh -c "'
    'npm install --prefer-offline 2>&1 | tail -3 && '
    'npx vitest run --reporter=verbose 2>&1'
    '" 2>&1 | tail -60'
)
_, stdout, stderr = client.exec_command(cmd, timeout=600)
out = stdout.read().decode()
err = stderr.read().decode()
out_clean = out.encode('ascii', errors='replace').decode('ascii')
print(out_clean)
if err.strip():
    err_clean = err.encode('ascii', errors='replace').decode('ascii')
    print("STDERR:", err_clean[-1000:])

# Run backend tests
print()
print("=" * 60)
print("BACKEND TESTS")
print("=" * 60)
cmd = (
    'cd /opt/aiclone/backend && '
    'docker compose exec -T app python -m pytest tests/ --tb=short --cov=app --cov-report=term-missing 2>&1 | tail -20'
)
_, stdout, stderr = client.exec_command(cmd, timeout=300)
out = stdout.read().decode()
print(out)

client.close()
print("All tests done")

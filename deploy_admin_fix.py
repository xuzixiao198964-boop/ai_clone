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
    print(f"\n>>> {cmd[:120]}")
    _, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode()
    err = stderr.read().decode()
    text = (out + err).encode('ascii', errors='replace').decode('ascii')
    if text.strip():
        print(text[-4000:] if len(text) > 4000 else text)
    return out, err

run('cd /opt/aiclone && tar xzf project.tar.gz')

# Clean orphaned files
run('rm -rf /opt/aiclone/frontend/src/pages/Admin')
run('rm -f /opt/aiclone/frontend/src/pages/AdminDashboard/ApiKeys.tsx')
run('rm -f /opt/aiclone/frontend/src/pages/AdminDashboard/ApiKeys.test.tsx')

# Rebuild frontend only (backend unchanged)
run('cd /opt/aiclone/backend && docker compose build --no-cache frontend 2>&1 | tail -5')
run('cd /opt/aiclone/backend && docker compose up -d 2>&1')

print("\nWaiting for startup...")
time.sleep(8)

# Verify services
run('docker ps --format "table {{.Names}}\t{{.Status}}"')
run('curl -s http://localhost/health')

# Run frontend tests with coverage
print("\n" + "=" * 70)
print("FRONTEND TESTS")
print("=" * 70)
run(
    'cd /opt/aiclone/frontend && docker run --rm -v /opt/aiclone/frontend:/work -w /work '
    'node:20-alpine sh -c "npm install --prefer-offline 2>&1 | tail -3 && npx vitest run --coverage 2>&1" '
    '| tail -30',
    timeout=600,
)

# Verify admin login
print("\n=== Admin Login ===")
run('curl -s http://localhost/api/v1/auth/login -H "Content-Type: application/json" -d \'{"phone":"admin","password":"admin123"}\'')

client.close()
print("\n=== Done ===")

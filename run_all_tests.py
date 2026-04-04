import paramiko, time

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

print("=" * 60)
print("BACKEND TESTS")
print("=" * 60)
cmd = (
    'cd /opt/aiclone/backend && '
    'docker compose exec -T app pip install pytest pytest-asyncio pytest-cov httpx aiosqlite -q 2>&1 | tail -3 && '
    'docker compose exec -T app python -m pytest tests/ -v --tb=short --cov=app --cov-report=term-missing 2>&1'
)
stdin, stdout, stderr = client.exec_command(cmd, timeout=300)
out = stdout.read().decode()
err = stderr.read().decode()
print(out[-3000:] if len(out) > 3000 else out)
if err.strip():
    print("STDERR:", err[-1000:])

print()
print("=" * 60)
print("FRONTEND TESTS")
print("=" * 60)
cmd = (
    'cd /opt/aiclone/backend && '
    'docker compose exec -T frontend sh -c "cd /app && npm test -- --run --reporter=verbose 2>&1" '
)
stdin, stdout, stderr = client.exec_command(cmd, timeout=300)
out = stdout.read().decode()
err = stderr.read().decode()
print(out[-3000:] if len(out) > 3000 else out)
if err.strip():
    print("STDERR:", err[-1000:])

client.close()
print("\nAll tests done")

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

cmd = (
    'cd /opt/aiclone/frontend && '
    'docker run --rm -v /opt/aiclone/frontend:/work -w /work '
    'node:20-alpine sh -c "'
    'npm install --prefer-offline 2>&1 | tail -3 && '
    'npx vitest run --reporter=verbose 2>&1'
    '"'
)

print("Running frontend tests in node:20-alpine container...")
stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
out = stdout.read().decode()
err = stderr.read().decode()
out_clean = out.encode('ascii', errors='replace').decode('ascii')
print(out_clean[-5000:] if len(out_clean) > 5000 else out_clean)
if err.strip():
    err_clean = err.encode('ascii', errors='replace').decode('ascii')
    print("STDERR:", err_clean[-2000:])

client.close()
print("\nFrontend tests done")

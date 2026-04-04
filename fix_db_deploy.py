import paramiko, time

HOST = "67.209.191.197"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=22, username="root", password="HgzZUEe7HUh8")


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
    return out


# Add the missing column to the users table
run('cd /opt/aiclone/backend && docker compose exec -T postgres psql -U aiclone -d aiclone -c "ALTER TABLE users ADD COLUMN IF NOT EXISTS onboarding_completed BOOLEAN DEFAULT FALSE;" 2>&1')

# Restart the app container
run("cd /opt/aiclone/backend && docker compose restart app 2>&1")
time.sleep(15)

run("curl -s http://localhost/health")

# Run backend tests
run('cd /opt/aiclone/backend && docker compose exec -T app python -m pytest --cov=app --cov-report=term-missing -q 2>&1 | tail -10')

print("\nDone")
ssh.close()

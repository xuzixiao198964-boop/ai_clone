import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

cmds = [
    ('Stop existing', 'cd /opt/aiclone/backend && docker compose down 2>&1'),
    ('Start all services', 'cd /opt/aiclone/backend && docker compose up -d 2>&1'),
    ('Wait for startup', 'sleep 10'),
    ('Check containers', 'docker ps --format "table {{.Names}}\\t{{.Status}}\\t{{.Ports}}"'),
    ('Check app logs', 'cd /opt/aiclone/backend && docker compose logs app 2>&1 | tail -15'),
    ('Test health direct', 'curl -sf http://localhost:8000/health || echo FAIL'),
    ('Test via nginx', 'curl -sf http://localhost/health || echo FAIL'),
    ('Test register', 'curl -sf -X POST http://localhost:8000/api/v1/auth/register -H "Content-Type: application/json" -d \'{"phone":"13800001111","password":"test123","nickname":"TestUser"}\' || echo FAIL'),
]

for name, cmd in cmds:
    print(f'\n=== {name} ===')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
    ec = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    if out:
        print(out[:1500])
    if ec != 0:
        err = stderr.read().decode().strip()
        if err:
            print(f'ERR: {err[:500]}')

client.close()
print('\n=== Production deployment complete ===')

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

cmds = [
    ('Start services', 'cd /opt/aiclone/backend && docker compose up -d 2>&1 | tail -5'),
    ('Wait', 'sleep 10'),
    ('Check containers', 'docker ps --format "table {{.Names}}\\t{{.Status}}"'),
    ('Health check', 'curl -sf http://localhost/health || echo FAIL'),
    ('Frontend page', 'curl -sf http://localhost/ | head -3 || echo FRONTEND_FAIL'),
    ('Backend tests', 'cd /opt/aiclone/backend && docker compose run --rm --no-deps app pytest --cov=app --cov-report=term-missing tests/ -v 2>&1 | tail -50'),
    ('Frontend tests', 'docker run --rm -v /opt/aiclone/frontend:/app -w /app node:20-alpine sh -c "npm install 2>&1 | tail -3 && npm run test:coverage 2>&1"'),
]

for name, cmd in cmds:
    print(f'\n=== {name} ===')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
    ec = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    if out:
        if name in ('Backend tests', 'Frontend tests'):
            print(out[-4000:])
        else:
            print(out[:2000])
    if ec != 0:
        err = stderr.read().decode().strip()
        if err and len(err) > 0:
            print(f'Exit: {ec}')

client.close()
print('\n=== All tests complete ===')

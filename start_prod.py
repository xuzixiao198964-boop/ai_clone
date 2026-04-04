import paramiko
import time

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

cmds = [
    ('Stop existing', 'cd /opt/aiclone/backend && docker compose down 2>&1'),
    ('Start services', 'cd /opt/aiclone/backend && docker compose up -d 2>&1'),
    ('Wait', 'sleep 15'),
    ('Container status', 'docker ps -a --format "table {{.Names}}\\t{{.Status}}"'),
    ('App logs', 'cd /opt/aiclone/backend && docker compose logs app 2>&1 | tail -10'),
    ('Health check', 'curl -sf http://localhost:8000/health 2>&1 || echo HEALTH_FAIL'),
    ('Nginx check', 'curl -sf http://localhost/health 2>&1 || echo NGINX_FAIL'),
    ('Test register', "curl -sf -X POST http://localhost:8000/api/v1/auth/register "
     "-H 'Content-Type: application/json' "
     "-d '{\"phone\":\"13800001111\",\"password\":\"test123\",\"nickname\":\"TestUser\"}' "
     "2>&1 || echo REGISTER_FAIL"),
    ('Test login', "curl -sf -X POST http://localhost:8000/api/v1/auth/login "
     "-H 'Content-Type: application/json' "
     "-d '{\"phone\":\"13800001111\",\"password\":\"test123\"}' "
     "2>&1 || echo LOGIN_FAIL"),
]

for name, cmd in cmds:
    print(f'\n=== {name} ===')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
    ec = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    if out:
        print(out[:2000])
    if ec != 0:
        err = stderr.read().decode().strip()
        if err:
            print(f'ERR: {err[:500]}')

client.close()
print('\n=== Production deployment verification complete ===')

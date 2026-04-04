import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

cmds = [
    ('Stop all containers', 'docker stop $(docker ps -aq) 2>/dev/null; docker rm $(docker ps -aq) 2>/dev/null; docker network prune -f 2>/dev/null; echo cleaned'),
    ('Start services', 'cd /opt/aiclone/backend && docker compose up -d 2>&1'),
    ('Wait', 'sleep 15'),
    ('Containers', 'docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"'),
    ('Health API', 'curl -sf http://localhost:8000/health || echo API_FAIL'),
    ('Health Nginx', 'curl -sf http://localhost/health || echo NGINX_FAIL'),
    ('Frontend HTML', 'curl -sf http://localhost/ | head -5 || echo FRONTEND_FAIL'),
    ('API via Nginx', "curl -sf -X POST http://localhost/api/v1/auth/register "
     "-H 'Content-Type: application/json' "
     "-d '{\"phone\":\"13900001234\",\"password\":\"test123\",\"nickname\":\"FE_Test\"}' "
     "|| echo API_VIA_NGINX_FAIL"),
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
            print(f'ERR: {err[:300]}')

client.close()
print('\n=== All services running ===')

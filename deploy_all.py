import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('67.209.191.197', port=22, username='root', password='HgzZUEe7HUh8', timeout=30)

# Upload
sftp = client.open_sftp()
print('Uploading project...')
sftp.put(r'D:\work\AIClone\project.tar.gz', '/opt/aiclone/project.tar.gz')
sftp.close()
print('Upload done')

cmds = [
    ('Extract', 'cd /opt/aiclone && rm -rf backend frontend && tar xzf project.tar.gz && ls -la'),
    ('Stop containers', 'cd /opt/aiclone/backend && docker compose down 2>&1 || true'),
    ('Build all', 'cd /opt/aiclone/backend && docker compose build 2>&1 | tail -10'),
    ('Start services', 'cd /opt/aiclone/backend && docker compose up -d 2>&1'),
    ('Wait', 'sleep 15'),
    ('Check containers', 'docker ps --format "table {{.Names}}\\t{{.Status}}"'),
    ('Health check', 'curl -sf http://localhost/health || echo FAIL'),
    ('Frontend page', 'curl -sf http://localhost/ | head -5 || echo FAIL'),
]

for name, cmd in cmds:
    print(f'\n=== {name} ===')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
    ec = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    if out:
        print(out[:2000])
    if ec != 0:
        err = stderr.read().decode().strip()
        if err:
            print(f'ERR: {err[:500]}')

client.close()
print('\n=== Deployment complete ===')

#!/usr/bin/env python3
"""Write runtime config outside the clean source, then run a Go module."""
import os
from pathlib import Path

module = os.environ['APPLCM_MODULE']
base = Path('/usr/app')
if module in ('lcmcontroller', 'rescontroller'):
    source = Path('/opt/applcm/conf/app.conf').read_text()
    replacements = {
        'client_ssl_enable': 'false',
        'query_ssl_enable': 'false',
        'DB_SSL_ROOT_CERT': '"/usr/app/ssl/ca.crt"',
    }
    lines = []
    for line in source.splitlines():
        key = line.split('=', 1)[0].strip() if '=' in line else ''
        lines.append(f'{key} = {replacements[key]}' if key in replacements else line)
    (base / 'conf/app.conf').write_text('\n'.join(lines) + '\n')
elif module == 'k8splugin':
    (base / 'conf/config.yaml').write_text('''server:
  sslnotenabled: true
  sslciphers: TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384,TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256
  servername: edgegallery
  certfilepath: ssl/server_tls.crt
  keyfilepath: ssl/server_tls.key
  serverport: 8095
  httpsaddr: 0.0.0.0
  dbAdapter: pgDb
  dbSslMode: false
  dbsslfilepath: ssl/ca.crt
''')
else:
    raise SystemExit(f'Unknown APPLCM_MODULE: {module}')
os.execv('/opt/applcm/app', ['/opt/applcm/app'])

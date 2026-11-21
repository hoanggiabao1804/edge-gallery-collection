#!/usr/bin/env python3
"""Create runtime Beego config without changing the upstream checkout."""
import os
from pathlib import Path

template = Path('/opt/apprulemgr/app.conf').read_text()
settings = {
    'appname': 'apprulemgr',
    'httpport': '8096',
    'runmode': 'prod',
    'copyrequestbody': 'true',
    'EnableHTTP': 'true',
    'EnableHTTPS': 'false',
    'isHTTPS': 'false',
    'dbAdapter': 'pgDb',
    'DB_SSL_MODE': 'disable',
    'SSL_ROOT_CERT': '"/usr/app/ssl/ca.crt"',
    'DB_SSL_ROOT_CERT': '"/usr/app/ssl/ca.crt"',
    'retryLimit': '10',
    'retryInterval': '1',
}
lines = []
for line in template.splitlines():
    key = line.split('=', 1)[0].strip() if '=' in line else ''
    lines.append(f'{key} = {settings[key]}' if key in settings else line)
Path('/usr/app/conf/app.conf').write_text('\n'.join(lines) + '\n')
os.execv('/opt/apprulemgr/apprulemgr', ['/opt/apprulemgr/apprulemgr'])

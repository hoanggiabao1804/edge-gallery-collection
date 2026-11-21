#!/usr/bin/env python3
"""Read-only end-to-end smoke through the FE same-origin proxy."""
import json
import os
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

port = os.getenv('MEPM_FE_PORT', '38200')
base = f'http://127.0.0.1:{port}'
checks = [
    ('SPA', '/', 200, 'text/html'),
    ('FE health', '/healthz', 200, None),
    ('AppLCM', '/lcmcontroller/v1/health', 200, None),
    ('resource controller', '/rescontroller/v1/health', 200, None),
    ('AppRule Mgr', '/apprulemgr/v1/health', 200, None),
    ('MEP services via LCM', '/lcmcontroller/v1/mep/services', 200, None),
    ('MEP subscriptions via LCM', '/lcmcontroller/v1/mep/subscribe_statistic', 200, None),
]
errors = []
for name, path, expected, content_type in checks:
    try:
        with urlopen(base + path, timeout=8) as response:
            body = response.read()
            ok = response.status == expected and (not content_type or content_type in response.headers.get('Content-Type',''))
            if name.startswith('MEP '):
                payload = json.loads(body)
                ok = ok and payload.get('retCode') == 0
            print(f'{name}: HTTP {response.status}, {len(body)} bytes, {"OK" if ok else "FAIL"}')
            if not ok: errors.append(name)
    except Exception as exc:
        print(f'{name}: FAIL {exc}')
        errors.append(name)
try:
    req = Request(base + '/lcmcontroller/v1/login', data=b'', headers={'name':'admin','key':''}, method='POST')
    with urlopen(req, timeout=8) as response:
        data = json.load(response)
        ok = response.status == 200 and bool(data.get('authenticate_id'))
        print(f'LCM login: HTTP {response.status}, authenticate_id={data.get("authenticate_id")}, {"OK" if ok else "FAIL"}')
        if not ok: errors.append('LCM login')
except Exception as exc:
    print(f'LCM login: FAIL {exc}')
    errors.append('LCM login')
sys.exit(1 if errors else 0)

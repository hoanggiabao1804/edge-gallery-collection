#!/usr/bin/env python3
"""Check local HTTP readiness without changing AppD or sync state."""
import os
import sys
import urllib.error
import urllib.request

base = os.environ.get('APPRULEMGR_BASE', 'http://127.0.0.1:38096/apprulemgr')
url = base.rstrip('/') + '/v1/health'
try:
    with urllib.request.urlopen(url, timeout=5) as response:
        body = response.read().decode().strip()
        if response.status != 200 or body != 'ok':
            raise RuntimeError(f'Unexpected health: HTTP {response.status}, body={body!r}')
except (urllib.error.URLError, RuntimeError) as exc:
    print(f'FAIL {url}: {exc}', file=sys.stderr)
    raise SystemExit(1)
print(f'PASS {url}: 200 ok')

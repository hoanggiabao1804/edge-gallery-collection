#!/usr/bin/env python3
"""Read-only local smoke checks. No account or database mutation."""
import argparse
import json
import urllib.error
import urllib.request

p = argparse.ArgumentParser()
p.add_argument('--inventory', default='http://127.0.0.1:38093')
p.add_argument('--north', default='http://127.0.0.1:38103')
p.add_argument('--token-file', help='Optional path containing a current UserMgmt MECM token')
p.add_argument('--north-token-file', help='Optional path containing a current APPSTORE role token')
a = p.parse_args()
token = open(a.token_file, encoding='utf-8').read().strip() if a.token_file else None
north_token = open(a.north_token_file, encoding='utf-8').read().strip() if a.north_token_file else None
cases = [(a.inventory+'/inventory/v1/health', 200, None), (a.north+'/north/v1/health', 200, None),
         (a.inventory+'/inventory/v1/mepms', 200 if token else 401, token),
         (a.north+'/north/v1/mechosts', 200 if north_token else 401, north_token)]
failed = False
for url, expected, t in cases:
    req = urllib.request.Request(url, headers={'access_token': t} if t else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            code = res.status
    except urllib.error.HTTPError as ex:
        code = ex.code
    except Exception as ex:
        code = str(ex)
    ok = code == expected
    print(('PASS' if ok else 'FAIL'), url, code, 'expected', expected)
    failed |= not ok
raise SystemExit(1 if failed else 0)

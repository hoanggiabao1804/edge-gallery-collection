#!/usr/bin/env python3
"""Read-only AppO smoke; optional MECM token enables DB list check."""
import argparse
import urllib.error
import urllib.request

p = argparse.ArgumentParser()
p.add_argument('--base', default='http://127.0.0.1:38091')
p.add_argument('--tenant-id', default='39937079-99fe-4cd8-881f-04ca8c4fe09d')
p.add_argument('--token-file')
a = p.parse_args()
token = open(a.token_file, encoding='utf-8').read().strip() if a.token_file else None
cases = [(a.base+'/appo/v1/health', 200, None),
         (a.base+'/appo/v1/tenants/'+a.tenant_id+'/app_instance_infos', 200 if token else 401, token)]
fail = False
for url, expected, credential in cases:
    req = urllib.request.Request(url, headers={'access_token': credential} if credential else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as res: actual = res.status
    except urllib.error.HTTPError as ex: actual = ex.code
    except Exception as ex: actual = str(ex)
    good = actual == expected
    print(('PASS' if good else 'FAIL'), url, actual, 'expected', expected)
    fail |= not good
raise SystemExit(1 if fail else 0)

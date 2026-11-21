#!/usr/bin/env python3
"""Read-only MECM APM smoke; optional token file enables package-list check."""
import argparse
import urllib.error
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--base', default='http://127.0.0.1:38092')
parser.add_argument('--tenant-id', default='39937079-99fe-4cd8-881f-04ca8c4fe09d')
parser.add_argument('--token-file', help='Path to a current MECM JWT from User Management BE')
a = parser.parse_args()
token = open(a.token_file, encoding='utf-8').read().strip() if a.token_file else None
cases = [(a.base+'/apm/v1/health', 200, None),
         (a.base+'/apm/v1/tenants/'+a.tenant_id+'/packages', 200 if token else 401, token)]
failed = False
for url, expected, credential in cases:
    req = urllib.request.Request(url, headers={'access_token': credential} if credential else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            actual = response.status
    except urllib.error.HTTPError as exc:
        actual = exc.code
    except Exception as exc:
        actual = str(exc)
    good = actual == expected
    print(('PASS' if good else 'FAIL'), url, actual, 'expected', expected)
    failed |= not good
raise SystemExit(1 if failed else 0)

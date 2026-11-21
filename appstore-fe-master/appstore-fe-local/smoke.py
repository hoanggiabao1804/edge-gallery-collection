#!/usr/bin/env python3
"""Read-only AppStore FE proxy smoke; no account or token needed."""
import urllib.request
import urllib.error
import os
base = 'http://127.0.0.1:' + os.environ.get('APPSTORE_FE_PORT', '38198')
for path, expected, needle in [
    ('/healthz', 200, 'ok'),
    ('/', 200, 'EdgeGallery Appstore'),
    ('/local-login.html', 200, 'EdgeGallery AppStore'),
    ('/health', 200, 'ok'),
    ('/mec-appstore/health', 200, 'ok'),
    ('/mec-appstore/mec/appstore/v1/packages/pullable', 200, '[]'),
    ('/mec-appstore/mec/appstore/v1/apps', 401, ''),
    ('/mec/res/v2/error-info', 200, 'zh_CN'),
]:
    try:
        with urllib.request.urlopen(base + path, timeout=10) as response:
            code, body = response.status, response.read().decode(errors='replace')
    except urllib.error.HTTPError as error:
        code, body = error.code, error.read().decode(errors='replace')
    print(path, code)
    if code != expected or needle not in body:
        raise SystemExit(f'FAIL {path}: expected {expected}, {needle!r}; got {code} {body[:160]!r}')
print('AppStore FE proxy smoke: PASS')

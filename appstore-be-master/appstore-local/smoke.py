#!/usr/bin/env python3
"""Read-only smoke: HTTP ready and JWT guard."""
import urllib.error
import urllib.request

base = 'http://127.0.0.1:38099'

def check(path, expected):
    try:
        with urllib.request.urlopen(base + path, timeout=8) as response:
            code = response.status
    except urllib.error.HTTPError as error:
        code = error.code
    print(f'{path}: HTTP {code}, expected {expected}')
    if code != expected:
        raise SystemExit(1)

check('/health', 200)
check('/mec/appstore/v1/apps', 401)
check('/mec/appstore/v1/packages/pullable', 200)
check('/mec/appstore/v2/packages/pullable?limit=10&offset=0&appName=&sortType=DESC&sortItem=createTime', 200)

#!/usr/bin/env python3
"""Verify that the separately deployed backends are reachable before FE startup."""
import socket
import subprocess
import sys
from urllib.request import urlopen

CHECKS = [
    ('AppLCM', 'http://127.0.0.1:38094/lcmcontroller/v1/health'),
    ('rescontroller', 'http://127.0.0.1:38098/rescontroller/v1/health'),
    ('AppRule Mgr', 'http://127.0.0.1:38096/apprulemgr/v1/health'),
]
NETWORKS = ['applcm-local_applcm', 'apprulemgr-local_apprulemgr']
failed = False
for network in NETWORKS:
    result = subprocess.run(['docker', 'network', 'inspect', network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f'{network}: {"OK" if result.returncode == 0 else "MISSING"}')
    failed |= result.returncode != 0
for name, url in CHECKS:
    try:
        with urlopen(url, timeout=4) as response:
            ok = response.status == 200
            print(f'{name}: HTTP {response.status}')
            failed |= not ok
    except Exception as exc:
        print(f'{name}: {exc}')
        failed = True
sys.exit(1 if failed else 0)

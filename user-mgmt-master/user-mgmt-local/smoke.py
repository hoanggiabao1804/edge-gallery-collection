#!/usr/bin/env python3
"""Exercise User Management token issuance and AppLCM JWT verification."""
import argparse
import http.cookiejar
import json
from pathlib import Path
import urllib.error
import urllib.request
import uuid

HERE = Path(__file__).resolve().parent
values = dict(line.split("=", 1) for line in (HERE / ".env").read_text().splitlines()
              if line and not line.startswith("#") and "=" in line)
base = f"http://127.0.0.1:{values.get('USER_MGMT_PORT', '38067')}"
cookies = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))

parser = argparse.ArgumentParser()
parser.add_argument("--skip-mecm", action="store_true", help="Only test token issuance")
args = parser.parse_args()

def call(method, url, body=None, headers=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with opener.open(req, timeout=15) as res:
            return res.status, res.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()

status, body = call("GET", base + "/health")
assert status == 200 and body.strip() == "ok", f"health failed: HTTP {status} {body[:250]}"
xsrf = next((cookie.value for cookie in cookies if cookie.name == "XSRF-TOKEN"), None)
assert xsrf, "GET /health did not set XSRF-TOKEN"
print("U01 health and XSRF: PASS")

status, body = call("POST", base + "/v1/accesstoken",
                    {"userFlag": "admin", "password": values["USER_MGMT_ADMIN_PASSWORD"]},
                    {"Content-Type": "application/json", "X-XSRF-TOKEN": xsrf})
assert status == 200, f"token failed: HTTP {status} {body[:250]}"
response = json.loads(body)
token = response["accessToken"]
tenant = response["userId"]
assert token.count(".") == 2 and tenant, "Invalid token response"
print("U02 real User Management token: PASS")
print(f"tenantId={tenant}")

if not args.skip_mecm:
    url = f"http://127.0.0.1:38094/lcmcontroller/v1/tenants/{tenant}/hosts"
    status, body = call("GET", url, headers={"access_token": token})
    assert status in (200, 404), f"AppLCM rejected valid JWT: HTTP {status} {body[:250]}"
    if status == 404:
        assert '"retCode":31303' in body, f"Unexpected AppLCM 404: {body[:250]}"
    print(f"U03 AppLCM accepts signed token: PASS (HTTP {status}; 404 means no host records)")
    status, _ = call("GET", url, headers={"access_token": "invalid.jwt.signature"})
    assert status in (401, 403), f"AppLCM accepted malformed JWT or returned unexpected HTTP {status}"
    print("U04 AppLCM rejects malformed token: PASS")

    app_id = str(uuid.uuid4())
    rule_url = (f"http://127.0.0.1:38096/apprulemgr/v1/tenants/{tenant}"
                f"/app_instances/{app_id}/appd_configuration")
    status, body = call("GET", rule_url, headers={"access_token": token})
    assert status in (200, 404), f"AppRuleMgr rejected valid JWT: HTTP {status} {body[:250]}"
    print(f"U05 AppRuleMgr accepts signed token: PASS (HTTP {status})")
    status, _ = call("GET", rule_url, headers={"access_token": "invalid.jwt.signature"})
    assert status in (401, 403), f"AppRuleMgr accepted malformed JWT or returned unexpected HTTP {status}"
    print("U06 AppRuleMgr rejects malformed token: PASS")

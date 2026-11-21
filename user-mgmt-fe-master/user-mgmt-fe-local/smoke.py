#!/usr/bin/env python3
"""Read-only checks for the User Management FE and its same-origin BE proxy."""
import argparse
import http.cookiejar
import re
import urllib.error
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="http://127.0.0.1:38068")
args = parser.parse_args()
base = args.base.rstrip("/")
cookies = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))


def get(path):
    request = urllib.request.Request(base + path, headers={"Accept": "*/*"})
    try:
        with opener.open(request, timeout=15) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read()


status, headers, body = get("/")
assert status == 200 and b'id="app"' in body, f"Vue index: HTTP {status}"
match = re.search(rb'src="(js/app\.[^"]+\.js)"', body)
assert match, "Vue app bundle reference missing from index"
bundle_status, bundle_headers, bundle = get("/" + match.group(1).decode())
assert bundle_status == 200 and len(bundle) > 1000 and "javascript" in bundle_headers.get_content_type(), (
    f"Vue bundle: HTTP {bundle_status}"
)
print("FE01 Vue index and JavaScript bundle: PASS")


status, headers, body = get("/healthz")
assert status == 200 and body.strip() == b"ok", f"FE health: HTTP {status}"
print("FE02 Nginx health: PASS")

status, headers, body = get("/health")
assert status == 200 and body.strip() == b"ok", f"BE proxy: HTTP {status}"
assert any(cookie.name == "XSRF-TOKEN" for cookie in cookies), "BE CSRF cookie missing"
print("FE03 User Management BE proxy and CSRF cookie: PASS")

status, headers, body = get("/v1/identity/verifycode-image?sequence=smoke")
assert status == 200 and headers.get_content_type() == "image/jpeg" and body.startswith(b"\xff\xd8"), (
    f"CAPTCHA proxy: HTTP {status}, content-type {headers.get_content_type()}"
)
assert any(cookie.name == "AUTHSERVERSESSIONID" for cookie in cookies), "session cookie missing"
print("FE04 CAPTCHA image and session cookie: PASS")

status, headers, body = get("/auth/login-info")
assert status in (200, 404), f"Login-info proxy: HTTP {status}"
print(f"FE05 Login-info proxy: PASS (HTTP {status}; 404 means anonymous)")

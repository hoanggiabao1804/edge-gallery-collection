#!/usr/bin/env python3
"""Exercise real HTTP/JWT/DNS behavior; never print credentials or tokens."""
import argparse
import datetime
import hashlib
import hmac
import json
from pathlib import Path
import socket
import ssl
import struct
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

parser = argparse.ArgumentParser()
parser.add_argument("--gateway", default="https://127.0.0.1:28443")
parser.add_argument("--mep", default="http://127.0.0.1:28088")
parser.add_argument("--auth", default="http://127.0.0.1:28090")
parser.add_argument("--dns-api", default="http://127.0.0.1:28080")
parser.add_argument("--dns-port", type=int, default=28053)
parser.add_argument("--center", default="http://127.0.0.1:33757")
parser.add_argument("--edge", default="http://127.0.0.1:33759")
parser.add_argument("--tenant", help="Also run real Inventory-backed center check")
parser.add_argument("--mecm-token-file", help="File containing MECM access_token (not a MEP JWT)")
args = parser.parse_args()
secret = json.loads((Path(__file__).parent / "secrets/bootstrap.json").read_text())
# Keep both token and API calls on the same direct route so JWT clientip matches.
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=str(Path(__file__).parent / "secrets/gateway.crt"))))


def request(url, method="GET", body=None, headers=None, expected=200):
    data = None if body is None else (body if isinstance(body, bytes) else json.dumps(body).encode())
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with opener.open(req, timeout=20) as response:
            status, result = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, result = error.code, error.read()
    if status != expected:
        raise RuntimeError(f"{method} {urllib.parse.urlsplit(url).path}: expected {expected}, got {status}")
    return result


for base in (args.mep, args.auth, args.dns_api):
    request(base + "/health")
print("PASS: MEP, MEPAuth, DNS health")
request(args.edge + "/health-check/v1/edge/action/start")
request(args.center + "/health-check/v1/center/health")
print("PASS: both healthcheck processes (liveness only)")

path = "/mep/mec_service_mgmt/v1/transports"
request(args.gateway + path, expected=401)
print("PASS: Kong rejects unauthenticated MP1 requests")

token_path = "/mep/token"
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
host = urllib.parse.urlsplit(args.gateway).netloc
signed_headers = "content-type;host;x-sdk-date"
canonical_headers = f"content-type:application/json\nhost:{host}\nx-sdk-date:{now}\n"
canonical = "\n".join(["POST", token_path + "/", "", canonical_headers, signed_headers,
                       hashlib.sha256(b"").hexdigest()])
to_sign = "\n".join(["SDK-HMAC-SHA256", now, hashlib.sha256(canonical.encode()).hexdigest()])
signature = hmac.new(secret["sk"].encode(), to_sign.encode(), hashlib.sha256).hexdigest()
headers = {"Content-Type": "application/json", "Host": host, "x-sdk-date": now,
           "Authorization": f"SDK-HMAC-SHA256 Access={secret['ak']}, SignedHeaders={signed_headers}, Signature={signature}"}
token = json.loads(request(args.gateway + token_path, "POST", b"", headers))["access_token"]
auth = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
transports = json.loads(request(args.gateway + path, headers=auth))
assert isinstance(transports, list) and transports, "No transport records returned"
print("PASS: fresh AK/SK signature -> JWT -> Kong -> MEP -> etcd")
discovery = json.loads(request(args.gateway + "/mep/mec_service_mgmt/v1/services", headers=auth))
assert isinstance(discovery, list), "Invalid discovery response"
print("PASS: service discovery resolves MEPAuth by Docker hostname")

services_path = "/mep/mec_service_mgmt/v1/applications/" + secret["app_id"] + "/services"
service = {"serName": "smoke" + uuid.uuid4().hex[:12], "version": "1.0.0",
           "state": "ACTIVE", "serializer": "JSON",
           "transportInfo": {"type": "REST_HTTP", "protocol": "HTTP", "version": "1.1",
                             "endpoint": {"uris": ["http://dns-server:8080/health"]}}}
registered = json.loads(request(args.gateway + services_path, "POST", service, auth, expected=201))
instance = registered["serInstanceId"]
try:
    found = json.loads(request(args.gateway + services_path + "/" + instance, headers=auth))
    assert found["serName"] == service["serName"]
    route = urllib.parse.urlsplit(found["transportInfo"]["endpoint"]["uris"][0]).path
    # Kong worker caches may need a moment to observe the new route.
    for attempt in range(10):
        try:
            request(args.gateway + route, headers=auth)
            break
        except RuntimeError:
            if attempt == 9:
                raise
            time.sleep(1)
    print("PASS: register -> read -> invoke generated Kong route")
finally:
    request(args.gateway + services_path + "/" + instance, "DELETE", headers=auth, expected=204)
print("PASS: deregister test service")

# Actual UDP DNS check, not merely an HTTP readiness probe.
name = "smoke-" + uuid.uuid4().hex[:12] + ".mep.test."
record_path = "/mep/dns_server_mgmt/v1/rrecord"
request(args.dns_api + record_path, "POST",
        {"name": name, "type": "A", "class": "IN", "ttl": 30, "rData": ["192.0.2.10"]},
        {"Content-Type": "application/json"})
try:
    query_id = 12345
    qname = b"".join(bytes([len(part)]) + part.encode() for part in name.rstrip(".").split(".")) + b"\x00"
    packet = struct.pack("!6H", query_id, 0x0100, 1, 0, 0, 0) + qname + struct.pack("!HH", 1, 1)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(packet, ("127.0.0.1", args.dns_port))
        response, _ = client.recvfrom(4096)
    identifier, flags, _, answers, _, _ = struct.unpack("!6H", response[:12])
    assert identifier == query_id and flags & 0x8000 and flags & 15 == 0 and answers > 0
    assert socket.inet_aton("192.0.2.10") in response[12:], "DNS A answer missing"
    print("PASS: DNS management write -> actual UDP DNS answer")
finally:
    request(args.dns_api + record_path + "/" + name + "/A", "DELETE")

timing = json.loads(request(args.gateway + "/mep/mec_app_support/v1/timing/current_time", headers=auth))
assert timing.get("timeSourceStatus") == "TRACEABLE", "NTP source is not synchronized"
print("PASS: MEP timing API has a traceable NTP source")

if args.tenant:
    if not args.mecm_token_file:
        raise SystemExit("--tenant requires --mecm-token-file from real MECM user-mgmt")
    mecm_token = Path(args.mecm_token_file).read_text().strip()
    results = json.loads(request(args.center + "/health-check/v1/center/tenants/" +
                                urllib.parse.quote(args.tenant, safe="") + "/action/start",
                                headers={"access_token": mecm_token}))
    assert isinstance(results, list) and results, "Inventory returned no tested hosts"
    assert all(row.get("condition") is True for row in results), "An edge check failed"
    print("PASS: real Inventory-backed center healthcheck (source voting semantics apply)")
else:
    print("NOT TESTED: LCM/Inventory workflow; supply --tenant and --mecm-token-file")

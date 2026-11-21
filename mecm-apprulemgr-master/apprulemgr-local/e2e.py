#!/usr/bin/env python3
"""Exercise create/get/update/delete on a unique disposable AppD."""
import json
import sys
import urllib.error
import urllib.request
import uuid

base = 'http://127.0.0.1:38096/apprulemgr/v1'
tenant_id = str(uuid.uuid4())
app_id = str(uuid.uuid4())
app_name = 'apprule-smoke-' + app_id[:8]
dns_id = 'dns-' + app_id[:8]
dns_domain = 'apprule-' + app_id[:8] + '.test.'
path = f'{base}/tenants/{tenant_id}/app_instances/{app_id}/appd_configuration'
sync_deleted = f'{base}/tenants/{tenant_id}/app_instances/appd_configuration/sync_deleted'
sync_updated = f'{base}/tenants/{tenant_id}/app_instances/appd_configuration/sync_updated'
created = False

def call(method, url, body=None, origin=None):
    payload = json.dumps(body).encode() if body is not None else None
    headers = {'Content-Type': 'application/json'}
    if origin: headers['Origin'] = origin
    request = urllib.request.Request(url, data=payload, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            raw = response.read().decode()
            result = json.loads(raw)
            print(method, response.status, result)
            return result
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode()
        raise RuntimeError(f'{method} HTTP {exc.code}: {detail}') from exc

try:
    print(f'tenantId={tenant_id} appInstanceId={app_id} appName={app_name}')
    dns = {'dnsRuleId': dns_id, 'domainName': dns_domain, 'ipAddressType': 'IP_V4',
           'ipAddress': '192.0.2.10', 'ttl': 30}
    create = call('POST', path, {'appName': app_name, 'appSupportMp1': False,
                                 'appTrafficRule': [], 'appDNSRule': [dns]}, origin='MEPM')
    if create.get('configResult') != 'SUCCESS':
        raise RuntimeError('Create did not finish with SUCCESS')
    created = True
    synced = call('GET', sync_updated)
    if not synced.get('appdRuleUpdatedRecs'):
        raise RuntimeError('Sync updated did not return the new AppD')
    got = call('GET', path)
    if got.get('appName') != app_name or not (got.get('appDNSRule') or got.get('appDnsRule')):
        raise RuntimeError('GET after create did not return expected DNS AppD')
    dns['ttl'] = 60
    update = call('PUT', path, {'appName': app_name, 'appSupportMp1': False,
                                'appTrafficRule': [], 'appDNSRule': [dns]}, origin='MEPM')
    if update.get('configResult') != 'SUCCESS':
        raise RuntimeError('Update did not finish with SUCCESS')
    synced = call('GET', sync_updated)
    if not synced.get('appdRuleUpdatedRecs'):
        raise RuntimeError('Sync updated did not return the changed AppD')
    got = call('GET', path)
    if not (got.get('appDNSRule') or got.get('appDnsRule')) or (got.get('appDNSRule') or got.get('appDnsRule'))[0].get('ttl') != 60:
        raise RuntimeError('GET after update did not show TTL 60')
    delete = call('DELETE', path)
    if delete.get('configResult') != 'SUCCESS':
        raise RuntimeError('Delete did not finish with SUCCESS')
    created = False
    # This tenant is unique to this script. Clear its stale sync marker only.
    call('GET', sync_deleted)
    print('PASS AR02-AR07 AppD CRUD and sync via AppRule Mgr and MEP')
except Exception as exc:
    print(f'FAIL {exc}', file=sys.stderr)
    if created:
        try:
            call('DELETE', path)
            call('GET', sync_deleted)
            print('Cleaned up disposable AppD')
        except Exception as cleanup:
            print(f'Cleanup failed: {cleanup}; appInstanceId={app_id}', file=sys.stderr)
    raise SystemExit(1)

#!/usr/bin/env python3
"""Build an importable Postman collection from the checked-in scripts."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
base = '{{appruleBase}}/v1'
app_path = '/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration'
sync_path = '/tenants/{{tenantId}}/app_instances/appd_configuration'

def script(name):
    return (here / name).read_text().splitlines()

def request(identifier, name, method, path, *, body=None, before=None, after=None, description=''):
    data = {
        'name': f'{identifier} {name}',
        'request': {
            'method': method,
            'header': [{'key': 'Content-Type', 'value': 'application/json'}] if body else [],
            'url': {'raw': base + path, 'host': ['{{appruleBase}}'], 'path': ['v1'] + [x for x in path.split('/') if x]},
            'description': description,
        },
        'response': [],
        'event': [],
    }
    if identifier in ('AR02', 'AR04'):
        data['request']['header'].append({'key': 'origin', 'value': 'MEPM'})
    if body:
        data['request']['body'] = {'mode': 'raw', 'raw': json.dumps(body, ensure_ascii=False, indent=2),
                                   'options': {'raw': {'language': 'json'}}}
    if before:
        data['event'].append({'listen': 'prerequest', 'script': {'type': 'text/javascript', 'exec': script(before)}})
    if after:
        data['event'].append({'listen': 'test', 'script': {'type': 'text/javascript', 'exec': script(after)}})
    return data

dns_rule = {'dnsRuleId': 'dns-{{appInstanceId}}',
            'domainName': 'apprule-{{appInstanceId}}.test.',
            'ipAddressType': 'IP_V4', 'ipAddress': '192.0.2.10', 'ttl': 30}
create_body = {'appName': '{{appName}}', 'appSupportMp1': False,
               'appTrafficRule': [], 'appDNSRule': [dns_rule]}
update_body = {'appName': '{{appName}}', 'appSupportMp1': False,
               'appTrafficRule': [], 'appDNSRule': [{**dns_rule, 'ttl': 60}]}
items = [
    request('AR01', 'Health', 'GET', '/health', after='health-post-response.js'),
    request('AR02', 'Create AppD', 'POST', app_path, body=create_body,
            before='require-ids.js', after='save-task-post-response.js',
            description='Gọi MEP MM5 rồi chờ task hoàn tất; dùng appInstanceId mới nếu AppD đã tồn tại.'),
    request('AR03', 'Get AppD', 'GET', app_path, before='require-ids.js',
            after='get-post-response.js'),
    request('AR04', 'Update AppD', 'PUT', app_path, body=update_body,
            before='require-ids.js', after='save-task-post-response.js',
            description='Đổi TTL DNS từ 30 sang 60 để xác minh update.'),
    request('AR05', 'Delete AppD', 'DELETE', app_path, before='require-ids.js',
            after='save-task-post-response.js', description='Chạy cuối cùng; xóa AppD trên MEP.'),
    request('AR06', 'Sync updated', 'GET', sync_path + '/sync_updated',
            before='require-tenant.js', after='sync-post-response.js',
            description='Có side effect: đánh dấu record đã đồng bộ.'),
    request('AR07', 'Sync deleted', 'GET', sync_path + '/sync_deleted',
            before='require-tenant.js', after='sync-post-response.js',
            description='Có side effect: xóa stale records sau khi trả response.'),
]
collection = {
    'info': {'name': 'MECM AppRule Mgr local',
             '_postman_id': 'apprulemgr-local-7-routes',
             'description': 'AR01-AR07 map các route đăng ký thực tế trong routers/router.go. AR06/AR07 có side effect.',
             'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
    'item': items,
}
(here / 'apprulemgr-local.postman_collection.json').write_text(
    json.dumps(collection, ensure_ascii=False, indent=2) + '\n')
print('Wrote 7-request collection')

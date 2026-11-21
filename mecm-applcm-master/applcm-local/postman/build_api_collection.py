#!/usr/bin/env python3
"""Build all AppLCM/rescontroller REST requests from the route checklist."""
import copy
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
checklist = (here.parent / 'API-TEST-CHECKLIST.md').read_text()
pattern = re.compile(r'^\| (L\d{2}|R\d{2}) \| (GET|POST|PUT|DELETE) \| `([^`]+)` \| `([^`]+)` \| ([^|]+) \| ([^|]+) \|$', re.M)
rows = {match.group(1): match.groups()[1:] for match in pattern.finditer(checklist)}
expected = {f'L{i:02d}' for i in range(1, 36)} | {f'R{i:02d}' for i in range(1, 26)}
if set(rows) != expected:
    raise SystemExit(f'Checklist IDs mismatch: missing={sorted(expected-set(rows))}, extra={sorted(set(rows)-expected)}')

smoke = json.loads((here / 'applcm-smoke.postman_collection.json').read_text())
smoke_test = smoke['event'][0]
guard = (here / 'guard-mecm-token.js').read_text().splitlines()
save_ids = (here / 'save-ids-post-response.js').read_text().splitlines()

host_body = {
    'mechostIp': '{{hostIp}}', 'mechostName': 'minikube', 'zipCode': '100000',
    'city': 'Hanoi', 'address': 'local-lab', 'affinity': 'local',
    'coordinates': '', 'vim': 'k8s', 'origin': 'MEPM', 'hwcapabilities': [],
}
json_bodies = {
    'L08': host_body,
    'L09': host_body,
    'L14': {'appInstances': '{{appInstanceId}}'},
    'L20': {'hostIp': '{{hostIp}}', 'packageId': '{{packageId}}',
            'appName': '{{appName}}', 'origin': 'MEPM', 'parameters': {}},
    'L31': {'hostIp': ['{{hostIp}}'], 'origin': 'MEPM'},
    'R02': {'name': '{{flavorName}}', 'vcpus': 1, 'ram': 1024,
            'disk': 10, 'swap': 0, 'extraSpecs': {}},
    'R06': {'name': '{{networkName}}'},
    'R10': {'name': '{{securityGroupName}}'},
    'R14': {'securityGroupId': '{{securityGroupId}}', 'direction': 'ingress',
            'protocol': 'tcp', 'ethertype': 'IPv4', 'port_range_min': 8080,
            'port_range_max': 8080, 'remoteIpPrefix': '0.0.0.0/0'},
    'R16': {'name': '{{imageName}}', 'containerFormat': 'bare',
            'diskFormat': 'qcow2', 'minRam': 0, 'minDisk': 0, 'properties': {}},
    'R19': {'imageId': '{{imageId}}', 'resourceUri': '{{imageResourceUri}}'},
    'R21': {'name': '{{serverName}}', 'flavor': '{{flavorId}}',
            'imageRef': '{{imageId}}', 'securityGroups': [], 'netWorks': []},
    'R24': {'action': '{{serverAction}}'},
}
form_bodies = {
    'L17': [('hostIp', '{{hostIp}}', 'text'), ('configFile', '', 'file')],
    'L19': [('package', '', 'file'), ('origin', 'MEPM', 'text'),
            ('appId', '', 'text', True), ('packageId', '', 'text', True)],
}
# These handlers accept MECM JWT in access_token. L06/L07 use separate
# legacy name/key form fields; sync routes L14-L16 have no default guard.
auth_ids = ({'L05'} | {f'L{i:02d}' for i in range(8, 14)} |
            {f'L{i:02d}' for i in range(17, 36)} |
            {f'R{i:02d}' for i in range(2, 26)})
sync_ids = {'L15', 'L16', 'L27', 'L28', 'L34', 'L35'}
notes = {
    'L03': 'Hiện runtime local có thể trả HTTP 200 kèm body lỗi; test retCode sẽ báo FAIL.',
    'L06': 'Handler đọc legacy credential từ HTTP headers name/key, khác MECM JWT.',
    'L07': 'Handler đọc HTTP headers name/key/newkey. Đổi key thật trong DB; chỉ chạy khi có credential và chủ ý thay đổi.',
    'L08': 'Mẫu host K8s theo k8s-infra-guide. hostIp phải là IP thật từ minikube ip.',
    'L09': 'PUT dùng cùng schema MecHostInfo; chỉnh giá trị theo host đã tạo.',
    'L14': 'appInstances là chuỗi UUID ngăn bởi dấu phẩy; terminate thật.',
    'L17': 'Chọn file kubeconfig không có đuôi tại k8s-infra-guide/.local/kubeconfig. Để Postman tự đặt multipart Content-Type.',
    'L18': 'Query hostIp vì handler đọc c.GetString("hostIp"). Xóa cấu hình thật.',
    'L19': 'Chọn CSAR thật cho field package. origin=MEPM; appId/packageId là form field tùy chọn, để disabled để server tự sinh. Response data.packageId được lưu.',
    'L20': 'Cần CSAR đã distribute và host K8s thật. Tạo appInstanceId UUID mới trước khi gửi.',
    'L21': 'Terminate workload AppLCM thật; chỉ chạy sau L20.',
    'L31': 'Phân phối package tới host thật. Body hostIp là mảng theo DistributeRequest.',
    'L34': 'Đồng bộ package chỉ trả bản ghi Origin=MEPM chưa sync; có side effect.',
    'L35': 'Trả stale package rồi tiêu thụ marker; có side effect.',
}

def event(kind, lines):
    return {'listen': kind, 'script': {'type': 'text/javascript', 'exec': lines}}


def make_item(identifier):
    method, path, controller, purpose, condition = rows[identifier]
    base = '{{lcmBase}}' if identifier.startswith('L') else '{{resourceBase}}'
    postman_path = re.sub(r':([A-Za-z][A-Za-z0-9_]*)',
                          lambda m: '{{' + m.group(1) + '}}', path)
    url = {'raw': base + postman_path, 'host': [base],
           'path': [part for part in postman_path.split('/') if part]}
    if identifier == 'L18':
        url['raw'] += '?hostIp={{hostIp}}'
        url['query'] = [{'key': 'hostIp', 'value': '{{hostIp}}'}]
    request = {
        'method': method, 'header': [], 'url': url,
        'description': (f'{identifier} | {controller} | {purpose.strip()}\n'
                        f'Điều kiện: {condition.strip()}.\n'
                        f'{notes.get(identifier, "")}'.strip()),
    }
    if identifier in {'L06', 'L07'}:
        request['header'].extend([{'key': 'name', 'value': '{{lcmName}}'},
                                  {'key': 'key', 'value': '{{lcmKey}}'}])
        if identifier == 'L07':
            request['header'].append({'key': 'newkey', 'value': '{{lcmNewKey}}'})
    if identifier in json_bodies:
        request['header'].append({'key': 'Content-Type', 'value': 'application/json'})
        request['body'] = {'mode': 'raw',
                           'raw': json.dumps(json_bodies[identifier], ensure_ascii=False, indent=2),
                           'options': {'raw': {'language': 'json'}}}
    elif identifier in form_bodies:
        fields = []
        for key, value, kind, *optional in form_bodies[identifier]:
            field = {'key': key, 'type': kind}
            if kind == 'file':
                field['src'] = value
            else:
                field['value'] = value
            if optional:
                field['disabled'] = True
            fields.append(field)
        request['body'] = {'mode': 'formdata', 'formdata': fields}
    if identifier in sync_ids:
        request['description'] += '\nChú ý: GET này có side effect lên trạng thái đồng bộ.'
    if method in {'POST', 'PUT', 'DELETE'}:
        request['description'] += '\nChú ý: request có thể thay đổi dữ liệu/hạ tầng.'
    item = {'name': f'{identifier} - {purpose.strip()}', 'request': request,
            'response': [], 'event': []}
    if identifier in auth_ids:
        item['event'].append(event('prerequest', guard))
    if identifier in {'L01', 'L02', 'L03', 'L04', 'R01'}:
        item['event'].append(copy.deepcopy(smoke_test))
    if identifier == 'L19':
        item['event'].append(event('test', save_ids))
    return item

folders = [
    ('LCM Controller: health, MEP and host (L01-L16)', [f'L{i:02d}' for i in range(1, 17)]),
    ('LCM Controller: package, instance, capability (L17-L35)', [f'L{i:02d}' for i in range(17, 36)]),
    ('rescontroller: OpenStack/Kubernetes resources (R01-R25)', [f'R{i:02d}' for i in range(1, 26)]),
]
collection = {
    'info': {'name': 'MECM AppLCM local - full API (60 routes)',
             '_postman_id': 'applcm-local-full-60-routes',
             'description': 'L01-L35 and R01-R25. Run individual requests; write and sync routes change state. See postman/README.md.',
             'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
    'auth': {'type': 'noauth'},
    'item': [{'name': name, 'item': [make_item(identifier) for identifier in ids]}
             for name, ids in folders],
}
output = here / 'applcm-api.postman_collection.json'
output.write_text(json.dumps(collection, ensure_ascii=False, indent=2) + '\n')
print(f'Wrote {output.name}: {sum(len(folder["item"]) for folder in collection["item"])} requests')

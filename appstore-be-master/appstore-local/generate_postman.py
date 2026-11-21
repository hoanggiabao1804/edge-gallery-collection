#!/usr/bin/env python3
"""Build a source-derived API checklist and Postman collection; no source modifications."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
out = root / 'appstore-local'
files = sorted((root / 'src/main/java/org/edgegallery/appstore/interfaces').rglob('*.java'))
files = [p for p in files if p.name.endswith('Controller.java') or p.name == 'HealthCheck.java']
items = []
for file in files:
    src = file.read_text()
    class_match = re.search(r'public class\s+\w+', src)
    if not class_match:
        continue
    head = src[:class_match.start()]
    bases = re.findall(r'@RequestMapping\s*\(\s*"([^"]+)"', head)
    base = bases[-1] if bases else ''
    pattern = re.compile(r'@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\s*\((.*?)\)', re.S)
    body = src[class_match.end():]
    for m in pattern.finditer(body):
        annotation = m.group(1)
        args = m.group(2)
        verb = annotation.replace('Mapping','').upper()
        if annotation == 'RequestMapping':
            mm = re.search(r'RequestMethod\.(GET|POST|PUT|DELETE|PATCH)', args)
            if not mm:
                continue
            verb = mm.group(1)
        pathm = re.search(r'(?:value|path)\s*=\s*"([^"]*)"', args) or re.search(r'^\s*"([^"]*)"', args)
        route = pathm.group(1) if pathm else ''
        segment = body[m.end():m.end()+2500]
        nextmap = re.search(r'@(?:GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\s*\(', segment)
        method = re.search(r'public\s+(?:[\w<>?,\s]+)\s+(\w+)\s*\(', segment)
        if not method or (nextmap and nextmap.start() < method.start()):
            continue
        before_method = segment[:method.start()]
        prem = re.search(r'@PreAuthorize\s*\(\s*"([^"]+)"\s*\)', before_method)
        role = prem.group(1) if prem else 'không @PreAuthorize'
        full = re.sub(r'/+', '/', base.rstrip('/') + '/' + route.lstrip('/'))
        if not full.startswith('/'): full = '/' + full
        if len(full) > 1: full = full.rstrip('/')
        vars_ = re.findall(r'\{([^{}]+)\}', full)
        for v in vars_:
            full = full.replace('{'+v+'}', '{{'+v+'}}')
        cond = 'DB/JWT'
        if any(k in full for k in ('action/test','action/publish','experience','action/push','action/pull','/mechosts','/action/sync')):
            cond = 'Cần tích hợp ATP/MECM/kho package tùy route'
        elif any(k in full for k in ('upload','/files','download','/icon','demoVideo')):
            cond = 'Cần file/kho package phù hợp'
        if full == '/health': cond = 'Local health, không token'
        if verb == 'POST' and full == '/mec/appstore/v1/messages': cond = 'Public callback, xem body contract'
        signature = segment[method.start():].split('{', 1)[0]
        def annotated_names(kind):
            result = []
            for hit in re.finditer(r'@' + kind + r'\s*\(([^)]*)\)', signature):
                name = re.search(r'(?:value|name)\s*=\s*"([^"]+)"', hit.group(1)) or re.search(r'^\s*"([^"]+)"', hit.group(1))
                if name:
                    nearby = signature[hit.end():hit.end()+120].split(',', 1)[0]
                    result.append({'name': name.group(1), 'optional': 'required = false' in hit.group(1), 'file': 'MultipartFile' in nearby})
            return result
        items.append(dict(module=file.stem, method=verb, path=full, role=role, condition=cond, function=method.group(1), params=annotated_names('RequestParam')+annotated_names('QueryParam'), parts=annotated_names('RequestPart'), jsonBody='@RequestBody' in signature))
items.sort(key=lambda x:(x['module'],x['path'],x['method']))
for i,x in enumerate(items,1): x['id']=f'AS{i:02d}'

lines = ['# AppStore BE API test checklist', '', f'Đối chiếu annotation trong source: **{len(items)} route** qua {len(set(x["module"] for x in items))} controller. ID AS01–AS{len(items):02d} trùng Postman collection.', '', 'Trừ các URL ngoại lệ trong `AccessTokenFilter`, API dùng header `access_token` là JWT thuần từ User Management; Auth Type Postman **No Auth**. Role `APPSTORE_TENANT`, `APPSTORE_ADMIN`, `APPSTORE_GUEST` được kiểm tra bởi `@PreAuthorize`. `không @PreAuthorize` vẫn có thể cần JWT bởi filter toàn cục. Địa chỉ `{{appstoreBase}}` là `http://127.0.0.1:38099`.', '', '| ID | Module | Method | Endpoint | Role | Điều kiện |','|---|---|---|---|---|---|']
for x in items:
    lines.append(f'| {x["id"]} | {x["module"]} | {x["method"]} | `{x["path"]}` | `{x["role"]}` | {x["condition"]} |')
(out/'API-TEST-CHECKLIST.md').write_text('\n'.join(lines)+'\n')

public = {'GET /health','POST /mec/appstore/v1/messages','GET /mec/appstore/v1/packages/pullable','GET /mec/appstore/v2/packages/pullable'}
collection = {'info':{'name':'AppStore BE local - complete source routes','description':'Source-derived routes. POST/PUT/PATCH bodies are templates and must be filled from request DTO/contract before execution. Review destructive requests before sending.','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},'item':[],'variable':[]}
for module in sorted(set(x['module'] for x in items)):
    group={'name':module,'item':[]}
    for x in (y for y in items if y['module']==module):
        url='{{appstoreBase}}'+x['path']
        req={'method':x['method'],'header':[],'url':url,'description':f'{x["role"]}. {x["condition"]}. Source: {x["module"]}.{x["function"]}. Body/params cần đối chiếu DTO trước khi gửi.'}
        if x['params']:
            req['url'] += '?' + '&'.join(q['name'] + '={{' + q['name'] + '}}' for q in x['params'])
            req['description'] += ' Query: ' + ', '.join(q['name'] + (' (optional)' if q['optional'] else '') for q in x['params']) + '.'
        if x['parts']:
            req['body']={'mode':'formdata','formdata':[{'key':q['name'],'type':'file' if q['file'] else 'text','src':'' if q['file'] else None,'value':None if q['file'] else '{{'+q['name']+'}}', 'disabled':q['optional']} for q in x['parts']]}
        elif x['jsonBody']:
            req['header'].append({'key':'Content-Type','value':'application/json'})
            req['body']={'mode':'raw','raw':'{}','options':{'raw':{'language':'json'}}}
        scripts=[]
        if f'{x["method"]} {x["path"]}' not in public and not ('/action/download-package' in x['path'] or '/action/download-icon' in x['path']):
            scripts=["const token = String(pm.environment.get('appstoreToken') || '').trim();", "if (!token) throw new Error('Thiếu appstoreToken: JWT User Management có role APPSTORE_*');", "pm.request.headers.upsert({key: 'access_token', value: token});"]
        entry={'name':f'{x["id"]} - {x["method"]} {x["path"]}','request':req}
        if scripts: entry['event']=[{'listen':'prerequest','script':{'type':'text/javascript','exec':scripts}}]
        if x['module'] in ('AppController','AppV2Controller') and (x['function'] in ('appRegistering','appRegister','appRegisterV2') or (x['method']=='POST' and x['path']=='/mec/appstore/v2/apps')):
            entry.setdefault('event', []).append({'listen':'test','script':{'type':'text/javascript','exec':["if (pm.response.code < 200 || pm.response.code >= 300) return;", "const data = pm.response.json();", "if (data.appId) pm.environment.set('appId', data.appId);", "if (data.packageId) pm.environment.set('packageId', data.packageId);"]}})
        if x['method'] == 'DELETE': entry['request']['description'] += ' THAO TÁC XÓA: chỉ chạy có chủ ý.'
        group['item'].append(entry)
    collection['item'].append(group)
(out/'postman/appstore-api.postman_collection.json').write_text(json.dumps(collection,ensure_ascii=False,indent=2)+'\n')
vars_ = sorted(set(re.findall(r'\{\{([^{}]+)\}\}', json.dumps(collection, ensure_ascii=False))) - {'appstoreBase','appstoreToken'})
values = {'appstoreBase':'http://127.0.0.1:38099','appstoreToken':'','appId':'','packageId':'','userId':'','appStoreId':'','hostId':'','orderId':'','messageId':'','platformId':'','limit':'10','offset':'0','sortType':'DESC','sortItem':'createTime','type':'APP','showType':'public','affinity':'local','industry':'demo','experienceAble':'false'}
env={'name':'appstore-local','values':[{'key':k,'value':values.get(k,''),'enabled':True,'type':'default'} for k in ['appstoreBase','appstoreToken']+vars_], '_postman_variable_scope':'environment'}
(out/'postman/appstore-local.postman_environment.json').write_text(json.dumps(env,ensure_ascii=False,indent=2)+'\n')
(out/'postman/save-ids-post-response.js').write_text("if (pm.response.code >= 200 && pm.response.code < 300) {\n  const data = pm.response.json();\n  if (data.appId) pm.environment.set('appId', data.appId);\n  if (data.packageId) pm.environment.set('packageId', data.packageId);\n}\n")
(out/'postman/guard-appstore-token.js').write_text("const token = String(pm.environment.get('appstoreToken') || '').trim();\nif (!token) throw new Error('Thiếu appstoreToken: JWT User Management có role APPSTORE_*');\npm.request.headers.upsert({key: 'access_token', value: token});\n")
print(f'{len(items)} routes, {len(set(x["module"] for x in items))} controllers, variables={vars_}')

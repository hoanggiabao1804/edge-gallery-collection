#!/usr/bin/env python3
import json
from pathlib import Path
p=Path(__file__).resolve().parent
root='{{appstoreFeBase}}'
def event(kind,script): return {'listen':kind,'script':{'type':'text/javascript','exec':(p/script).read_text().splitlines()}}
def request(id,name,method,path,body=None,events=None):
    r={'method':method,'url':root+path,'header':[]}
    if body is not None:
        r['header'].append({'key':'Content-Type','value':'application/json'})
        r['body']={'mode':'raw','raw':body,'options':{'raw':{'language':'json'}}}
    item={'name':id+' - '+name,'request':r,'response':[]}
    if events: item['event']=events
    return item
items=[
 request('AF01','Check AppStore FE health','GET','/healthz'),
 request('AF02','Load AppStore dashboard HTML','GET','/'),
 request('AF03','Open local login form','GET','/local-login.html'),
 request('AF04','Get User Management CSRF cookie','GET','/health',events=[{'listen':'test','script':{'type':'text/javascript','exec':["const xsrf=pm.cookies.get('XSRF-TOKEN') || (pm.response.headers.get('Set-Cookie')||'').match(/XSRF-TOKEN=([^;]+)/)?.[1];", "if (!xsrf) throw new Error('Không có XSRF-TOKEN');", "pm.environment.set('appstoreXsrfToken',xsrf);"]}}]),
 request('AF05','Get AppStore JWT from User Management','POST','/v1/accesstoken','{"userFlag":"{{appstoreUsername}}","password":"{{appstorePassword}}"}',[event('prerequest','token-pre-request.js'),event('test','save-token-post-response.js')]),
 request('AF06','Check AppStore BE through FE proxy','GET','/mec-appstore/health'),
 request('AF07','List public pullable packages','GET','/mec-appstore/mec/appstore/v1/packages/pullable'),
 request('AF08','List protected AppStore applications','GET','/mec-appstore/mec/appstore/v1/apps',events=[event('prerequest','guard-token.js')]),
 request('AF09','Load gateway error-code placeholder','GET','/mec/res/v2/error-info?modules=%5Bappstore%2Catp%5D'),
]
collection={'info':{'name':'AppStore FE local integration','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json','description':'Read-only FE/proxy and real User Management JWT flow. For all AppStore BE routes import appstore-be-master/appstore-local/postman collection.'},'item':items}
(p/'appstore-fe-local.postman_collection.json').write_text(json.dumps(collection,ensure_ascii=False,indent=2)+'\n')
